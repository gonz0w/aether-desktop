/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include "libs/content_selection.h"

struct content_selection_transfer {
	struct content_payload_owner *owner;
	struct content_ref ref;
	uint32_t representation;
	struct content_selection_options options;
	struct content_selection_result *result;
	enum content_selection_status status;
	size_t offset;
};

static bool source_current(Display *display, Atom selection,
	FSelectionSource source, void *context)
{
	struct content_selection_transfer *transfer = context;

	return transfer->options.current(display, selection, source,
		transfer->options.context);
}

static bool service(void *context)
{
	struct content_selection_transfer *transfer = context;

	return !transfer->options.service ||
		transfer->options.service(transfer->options.context);
}

static bool consume(const unsigned char *bytes, size_t offset, size_t length,
	void *context)
{
	struct content_selection_transfer *transfer = context;
	uint64_t now_ms = 0;

	if (!transfer->options.clock(transfer->options.context, &now_ms))
	{
		transfer->status = CONTENT_SELECTION_CLOCK;
		return false;
	}
	if (offset != transfer->offset)
	{
		transfer->status = CONTENT_SELECTION_INVALID;
		return false;
	}
	transfer->result->payload = content_payload_write(transfer->owner,
		transfer->ref, transfer->representation,
		CONTENT_PAYLOAD_ENCODED,
		offset, bytes, length, now_ms, &transfer->result->error);
	if (transfer->result->payload != CONTENT_PAYLOAD_OK)
	{
		transfer->status = CONTENT_SELECTION_PAYLOAD;
		return false;
	}
	transfer->offset += length;
	return true;
}

/* Read-only inspection after the owner's guarded zero-write validates ref and
 * prepared storage. Never mutate/acknowledge the embedded policy separately. */
static bool empty_producer(const struct content_payload_owner *owner,
	struct content_ref ref, const struct content_selection_part *parts,
	size_t count, enum content_hint *hint, size_t *capacity)
{
	for (size_t i = 0; i < owner->policy.limits.items; i++)
	{
		const struct content_payload_slot *slot = &owner->slots[i];

		if (slot->ref.epoch != ref.epoch || slot->ref.item != ref.item ||
			slot->ref.generation != ref.generation)
			continue;
		if (slot->count != count)
			return false;
		for (size_t j = 0; j < count; j++)
		{
			const struct content_payload_region *region =
				&slot->regions[j];

			if (region->representation != parts[j].representation ||
				region->capacity.decoded ||
				region->capacity.derived ||
				region->written.encoded)
				return false;
			capacity[j] = region->capacity.encoded;
		}
		*hint = slot->item->descriptor.hint;
		return true;
	}
	return false;
}

enum content_selection_status content_selection_receive(
	struct content_payload_owner *owner, struct content_ref ref,
	uint32_t representation,
	const struct content_selection_options *options,
	struct content_selection_result *result)
{
	struct content_selection_options request = options ? *options :
		(struct content_selection_options){0};
	struct content_selection_part part = {representation, request.target};

	request.target = None;
	return content_selection_receive_set(owner, ref, &part, 1, &request,
		result);
}

enum content_selection_status content_selection_receive_set(
	struct content_payload_owner *owner, struct content_ref ref,
	const struct content_selection_part *parts, size_t count,
	const struct content_selection_options *options,
	struct content_selection_result *result)
{
	struct content_selection_options request = options ? *options :
		(struct content_selection_options){0};
	struct content_selection_transfer transfer = {
		.owner = owner, .ref = ref, .options = request, .result = result,
		.status = CONTENT_SELECTION_OK
	};
	struct content_selection_part plan[CONTENT_REPRESENTATIONS_MAX];
	size_t capacity[CONTENT_REPRESENTATIONS_MAX];
	size_t lengths[CONTENT_REPRESENTATIONS_MAX];
	uint64_t start = 0, now_ms = 0;
	enum content_hint hint = CONTENT_HINT_ABSENT;
	size_t total = 0;

	if (!result)
		return CONTENT_SELECTION_INVALID;
	*result = (struct content_selection_result){
		.transfer = FSELECTION_INVALID,
		.payload = CONTENT_PAYLOAD_INVALID
	};
	if (!owner || !parts || !count || count > CONTENT_REPRESENTATIONS_MAX ||
		!options || !request.display || request.target != None ||
		request.selection == None || request.property == None ||
		request.source.owner == None || !request.source.epoch ||
		!request.source.generation || !request.current || !request.clock ||
		request.maximum > FSELECTION_TEXT_MAX_BYTES ||
		request.timeout_ms <= 0 ||
		request.timeout_ms > FSELECTION_TIMEOUT_MS)
		return CONTENT_SELECTION_INVALID;
	if (!request.maximum)
		request.maximum = FSELECTION_TEXT_MAX_BYTES;
	/* Snapshot all targets before invoking caller code. */
	for (size_t i = 0; i < count; i++)
	{
		plan[i] = parts[i];
		if (!plan[i].representation || plan[i].target == None)
			return CONTENT_SELECTION_INVALID;
		for (size_t j = 0; j < i; j++)
			if (plan[i].target == plan[j].target ||
				plan[i].representation == plan[j].representation)
				return CONTENT_SELECTION_INVALID;
	}
	if (!request.clock(request.context, &start))
		return CONTENT_SELECTION_CLOCK;
	result->payload = content_payload_write(owner, ref,
		plan[0].representation, CONTENT_PAYLOAD_ENCODED,
		0, NULL, 0, start, &result->error);
	if (result->payload != CONTENT_PAYLOAD_OK)
		return CONTENT_SELECTION_PAYLOAD;
	if (!empty_producer(owner, ref, plan, count, &hint, capacity))
		return CONTENT_SELECTION_INVALID;

	/* From this point, every failure owns exact-ref retirement. */
	result->producer_taken = true;
	if (hint != request.hint)
	{
		result->payload = CONTENT_PAYLOAD_REFUSED;
		result->error.policy = CONTENT_EXCLUDED;
		transfer.status = CONTENT_SELECTION_PAYLOAD;
		goto retire;
	}
	FSelectionSink sink = {.source = request.source,
		.current = source_current, .consume = consume,
		.context = &transfer};
	int remaining = request.timeout_ms;

	for (size_t i = 0; i < count; i++)
	{
		FSelectionReceipt receipt = {0};

		transfer.representation = plan[i].representation;
		transfer.offset = 0;
		sink.maximum = request.maximum - total;
		if (capacity[i] < sink.maximum)
			sink.maximum = capacity[i];
		result->transfer = FSelectionRequestExactTo(request.display,
			request.selection, plan[i].target, request.property,
			request.time, remaining,
			request.service ? service : NULL, &transfer, &sink,
			&receipt);
		if (result->transfer != FSELECTION_OK)
		{
			if (transfer.status == CONTENT_SELECTION_OK)
				transfer.status = CONTENT_SELECTION_TRANSFER;
			goto retire;
		}
		if (receipt.length != transfer.offset ||
			receipt.length > sink.maximum ||
			receipt.type != plan[i].target)
		{
			transfer.status = CONTENT_SELECTION_INVALID;
			goto retire;
		}
		if (XGetSelectionOwner(request.display, request.selection) !=
			request.source.owner || !request.current(request.display,
				request.selection, request.source, request.context))
		{
			result->transfer = FSELECTION_STALE_SOURCE;
			transfer.status = CONTENT_SELECTION_TRANSFER;
			goto retire;
		}
		/* Charge even the last observer to the common deadline. */
		if (!request.clock(request.context, &now_ms) || now_ms < start)
		{
			transfer.status = CONTENT_SELECTION_CLOCK;
			goto retire;
		}
		if (now_ms - start >= (uint64_t)request.timeout_ms)
		{
			result->transfer = FSELECTION_TIMED_OUT;
			transfer.status = CONTENT_SELECTION_TRANSFER;
			goto retire;
		}
		remaining = request.timeout_ms - (int)(now_ms - start);
		lengths[i] = receipt.length;
		total += receipt.length;
		/* Validate the producer before requesting another target. */
		if (i + 1 < count)
		{
			result->payload = content_payload_write(owner, ref,
				plan[i].representation, CONTENT_PAYLOAD_ENCODED,
				receipt.length, NULL, 0, now_ms, &result->error);
			if (result->payload != CONTENT_PAYLOAD_OK)
			{
				transfer.status = CONTENT_SELECTION_PAYLOAD;
				goto retire;
			}
		}
	}

	/* No external callback separates these prefix checks and publication. */
	for (size_t i = 0; i < count; i++)
	{
		result->payload = content_payload_write(owner, ref,
			plan[i].representation, CONTENT_PAYLOAD_ENCODED,
			lengths[i], NULL, 0, now_ms, &result->error);
		if (result->payload != CONTENT_PAYLOAD_OK)
			break;
	}
	if (result->payload == CONTENT_PAYLOAD_OK)
		result->payload = content_payload_publish(owner, ref,
			request.hint, now_ms, &result->error);
	if (result->payload != CONTENT_PAYLOAD_OK)
	{
		transfer.status = CONTENT_SELECTION_PAYLOAD;
		goto retire;
	}
	result->length = total;
	result->type = count == 1 ? plan[0].target : None;
	return CONTENT_SELECTION_OK;
retire:
	result->retirement = content_payload_retire(owner, ref,
		&result->retirement_error);
	result->error.cleanup_pending = result->error.cleanup_pending ||
		result->retirement_error.cleanup_pending;
	return transfer.status;
}
