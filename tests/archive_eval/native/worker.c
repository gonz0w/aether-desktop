/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <archive.h>
#include <archive_entry.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum
{
	max_encoded = 8 * 1024 * 1024,
	max_files = 256,
	max_name = 100,
	max_body = 1024 * 1024,
	max_total = 4 * 1024 * 1024
};

struct memory
{
	unsigned char *data;
	size_t size;
};

struct member
{
	char name[max_name + 1];
	const unsigned char *body;
	size_t size;
};

static bool append(struct memory *output, const void *data, size_t size)
{
	if (output->size > max_encoded || size > max_encoded - output->size)
		return false;
	memcpy(output->data + output->size, data, size);
	output->size += size;
	return true;
}

static uint32_t body_size(const unsigned char *data)
{
	return (uint32_t)data[0] | (uint32_t)data[1] << 8 |
		(uint32_t)data[2] << 16 | (uint32_t)data[3] << 24;
}

static bool parse_members(const struct memory *input,
	struct member *members, size_t *count)
{
	size_t position = 0, total = 0;

	*count = 0;
	while (position < input->size)
	{
		size_t name, size;
		struct member *member;

		if (*count == max_files || input->size - position < 5)
			return false;
		name = input->data[position];
		size = body_size(input->data + position + 1);
		position += 5;
		if (name == 0 || name > max_name || size > max_body ||
			size > max_total - total || name > input->size - position)
			return false;
		if (memchr(input->data + position, 0, name))
			return false;
		member = &members[*count];
		memcpy(member->name, input->data + position, name);
		member->name[name] = '\0';
		position += name;
		if (size > input->size - position)
			return false;
		member->body = input->data + position;
		member->size = size;
		position += size;
		total += size;
		(*count)++;
	}
	return true;
}

static bool create_archive(bool zip, const struct memory *input,
	struct memory *output)
{
	struct member members[max_files];
	struct archive *writer = NULL;
	struct archive_entry *entry = NULL;
	size_t count = 0;
	bool ok = false;

	if (!parse_members(input, members, &count))
		return false;
	writer = archive_write_new();
	entry = archive_entry_new();
	if (!writer || !entry)
		goto done;
	if (zip)
	{
		if (archive_write_set_format_zip(writer) != ARCHIVE_OK ||
			archive_write_zip_set_compression_store(writer) != ARCHIVE_OK)
			goto done;
	}
	else if (archive_write_set_format_ustar(writer) != ARCHIVE_OK)
		goto done;
	if (archive_write_set_bytes_per_block(writer, 0) != ARCHIVE_OK ||
		archive_write_open_memory(writer, output->data, max_encoded,
			&output->size) != ARCHIVE_OK)
		goto done;
	for (size_t i = 0; i < count; i++)
	{
		size_t position = 0;

		archive_entry_clear(entry);
		archive_entry_set_pathname(entry, members[i].name);
		archive_entry_set_filetype(entry, AE_IFREG);
		archive_entry_set_perm(entry, 0600);
		archive_entry_set_size(entry, (la_int64_t)members[i].size);
		archive_entry_set_mtime(entry, 315532800, 0);
		if (archive_write_header(writer, entry) != ARCHIVE_OK)
			goto done;
		while (position < members[i].size)
		{
			la_ssize_t written = archive_write_data(writer,
				members[i].body + position, members[i].size - position);

			if (written <= 0 || (size_t)written > members[i].size - position)
				goto done;
			position += (size_t)written;
		}
		if (archive_write_finish_entry(writer) != ARCHIVE_OK)
			goto done;
	}
	ok = archive_write_close(writer) == ARCHIVE_OK;
done:
	archive_entry_free(entry);
	if (writer && archive_write_free(writer) != ARCHIVE_OK)
		ok = false;
	return ok && output->size > 0 && output->size <= max_encoded;
}

static bool member_name(const char *name, size_t *length)
{
	*length = 0;
	if (!name)
		return false;
	while (*length <= max_name)
	{
		if (name[*length] == '\0')
			return *length > 0;
		(*length)++;
	}
	return false;
}

static bool format_matches(struct archive *reader, bool zip, bool empty)
{
	int format = archive_format(reader);

	if (archive_filter_count(reader) != 1 ||
		archive_filter_code(reader, 0) != ARCHIVE_FILTER_NONE)
		return false;
	if (zip)
		return format == ARCHIVE_FORMAT_ZIP;
	return format == ARCHIVE_FORMAT_TAR_USTAR ||
		(empty && format == ARCHIVE_FORMAT_TAR);
}

static bool read_archive(bool zip, bool extract, const struct memory *input,
	struct memory *output)
{
	struct archive *reader = archive_read_new();
	struct archive_entry *entry = NULL;
	size_t count = 0, total = 0;
	bool ok = false;

	if (!reader || archive_read_support_filter_none(reader) != ARCHIVE_OK)
		goto done;
	if ((zip ? archive_read_support_format_zip(reader) :
		archive_read_support_format_tar(reader)) != ARCHIVE_OK ||
		archive_read_open_memory(reader, input->data, input->size)
			!= ARCHIVE_OK)
		goto done;
	for (;;)
	{
		const char *name;
		unsigned char header[5], extra;
		la_int64_t declared;
		size_t length, size;
		int status = archive_read_next_header(reader, &entry);

		if (status == ARCHIVE_EOF)
		{
			ok = format_matches(reader, zip, count == 0) &&
				archive_read_close(reader) == ARCHIVE_OK;
			break;
		}
		if (status != ARCHIVE_OK || !format_matches(reader, zip, false) ||
			count == max_files || archive_entry_filetype(entry) != AE_IFREG ||
			archive_entry_hardlink(entry) || archive_entry_symlink(entry) ||
			!archive_entry_size_is_set(entry) ||
			archive_entry_is_encrypted(entry) > 0)
			goto done;
		declared = archive_entry_size(entry);
		if (declared < 0 || declared > max_body)
			goto done;
		size = (size_t)declared;
		name = archive_entry_pathname(entry);
		if (size > max_total - total || !member_name(name, &length))
			goto done;
		header[0] = (unsigned char)length;
		for (size_t i = 0; i < 4; i++)
			header[i + 1] = (unsigned char)((uint32_t)size >> (8 * i));
		if (!append(output, header, sizeof(header)) ||
			!append(output, name, length))
			goto done;
		if (extract)
		{
			size_t position = 0;

			if (size > max_encoded - output->size)
				goto done;
			while (position < size)
			{
				la_ssize_t received = archive_read_data(reader,
					output->data + output->size + position, size - position);

				if (received <= 0 || (size_t)received > size - position)
					goto done;
				position += (size_t)received;
			}
			if (archive_read_data(reader, &extra, 1) != 0)
				goto done;
			output->size += size;
		}
		else if (archive_read_data_skip(reader) != ARCHIVE_OK)
			goto done;
		count++;
		total += size;
	}
done:
	if (reader && archive_read_free(reader) != ARCHIVE_OK)
		ok = false;
	return ok;
}

int main(int argc, char **argv)
{
	struct memory input = {0}, output = {0};
	bool zip, create, extract;
	int result = EXIT_FAILURE;

	if (argc != 3 || (strcmp(argv[1], "ustar") && strcmp(argv[1], "zip")) ||
		ARCHIVE_VERSION_NUMBER != 3007002 ||
		archive_version_number() != ARCHIVE_VERSION_NUMBER)
		return result;
	if (strcmp(argv[2], "startup") == 0)
		return EXIT_SUCCESS;
	zip = strcmp(argv[1], "zip") == 0;
	create = strcmp(argv[2], "create") == 0;
	extract = strcmp(argv[2], "extract") == 0;
	if (!create && !extract && strcmp(argv[2], "list") != 0)
		return result;
	input.data = malloc(max_encoded + 1);
	output.data = malloc(max_encoded);
	if (!input.data || !output.data)
		goto done;
	input.size = fread(input.data, 1, max_encoded + 1, stdin);
	if (input.size > max_encoded || ferror(stdin) || !feof(stdin))
		goto done;
	if (!(create ? create_archive(zip, &input, &output) :
		read_archive(zip, extract, &input, &output)))
		goto done;
	if (fwrite(output.data, 1, output.size, stdout) == output.size &&
		fflush(stdout) == 0)
		result = EXIT_SUCCESS;
done:
	free(output.data);
	free(input.data);
	return result;
}
