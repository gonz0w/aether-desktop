#ifndef FVWM_AETHER_RESTART_H
#define FVWM_AETHER_RESTART_H

#include <stddef.h>
#include <stdint.h>
#include <string.h>

#define AETHER_RESTART_CAPACITY 4096

/* The diagnostic accepts only the complete two-client native record. */
static inline int aether_restart_record_valid(
	const unsigned char *data, size_t length, const char *version,
	unsigned long windows[2])
{
	const unsigned char *at = data, *end, *newline;
	unsigned versions = 0, mappings = 0, clients = 0, globals = 0;
	static const char *const window_fields[] = {
		"  [GEOMETRY] ", "  [MONITOR] ", "  [DESK] ", "  [LAYER] ",
		"  [PLACED_BY_BUTTON] ", "  [EWMH_DESKTOP] ", "  [FLAGS] "
	};
	static const char *const global_fields[] = {
		"  [MONITOR] ", "      [DESKTOP] ", "      [VIEWPORT] ",
		"      [SCROLL] ", "  [MISC] ", "  [STYLE] "
	};
	size_t field = 0;

	windows[0] = windows[1] = 0;
	if (!length || length > AETHER_RESTART_CAPACITY ||
	    data[length - 1] != '\n' || memchr(data, 0, length))
		return 0;
	end = data + length;
	while (at < end)
	{
		size_t line;

		newline = memchr(at, '\n', end - at);
		if (!newline || (line = newline - at) > 4000)
			return 0;
		if (line >= 15 && !memcmp(at, "[FVWM_VERSION] ", 15))
		{
			if (versions++ || mappings || clients || globals ||
			    line != 15 + strlen(version) ||
			    memcmp(at + 15, version, strlen(version)))
				return 0;
		}
		else if (line == 15 && !memcmp(at, "[MAPPING_ORDER]", 15))
		{
			if (!versions || mappings++ || clients || globals)
				return 0;
		}
		else if (line >= 9 && !memcmp(at, "[CLIENT] ", 9))
		{
			unsigned long xid = 0;

			if ((clients && field != 7) ||
			    !mappings || globals || clients == 2 ||
			    line <= 9 || line > 17)
				return 0;
			for (size_t i = 9; i < line; i++)
			{
				unsigned char c = at[i];
				unsigned value;

				if (c >= '0' && c <= '9')
					value = c - '0';
				else if (c >= 'a' && c <= 'f')
					value = c - 'a' + 10;
				else if (c >= 'A' && c <= 'F')
					value = c - 'A' + 10;
				else
					return 0;
				xid = xid * 16 + value;
			}
			if (!xid || (clients && windows[0] == xid))
				return 0;
			windows[clients++] = xid;
			field = 0;
		}
		else if (line == 8 && !memcmp(at, "[GLOBAL]", 8))
		{
			if (clients != 2 || field != 7 || globals++)
				return 0;
			field = 0;
		}
		else if (clients && field < (globals ? 6 : 7))
		{
			const char *expect = globals ?
				global_fields[field] : window_fields[field];
			size_t n = strlen(expect);

			if (line > n && !memcmp(at, expect, n))
				field++;
		}
		at = newline + 1;
	}
	return versions == 1 && mappings == 1 && clients == 2 &&
		globals == 1 && field == 6;
}

/* Ordered diagnostic IDs shared with the offline kernel. */
enum aether_restart_step
{
	AETHER_RECORD_VALID = 1,
	AETHER_WINDOWS_LOADED,
	AETHER_DEFAULTS_END,
	AETHER_CONFIG_BEGIN,
	AETHER_CONFIG_LAST,
	AETHER_CONFIG_ARGS_END,
	AETHER_CONFIG_END,
	AETHER_EVENT_LOOP,
	AETHER_CAPTURE_BEGIN,
	AETHER_TREE_READ,
	AETHER_FIRST_BEGIN,
	AETHER_FIRST_END,
	AETHER_SECOND_BEGIN,
	AETHER_SECOND_END,
	AETHER_CAPTURE_VERIFIED,
	AETHER_START_FUNCTIONS,
	AETHER_GLOBALS_BEGIN,
	AETHER_GLOBALS_END,
	AETHER_CONFIRM_BEGIN,
	AETHER_CONFIRM_END
};

/* The first menu Key takes the normal path to establish monitor history. */
static inline int aether_restart_literal_key(
	const char *line, size_t first, size_t last, uint64_t initial_epoch,
	uint64_t epoch, int monitors)
{
	return initial_epoch && initial_epoch == epoch && monitors == 1 &&
		first > 90 && first < 211 && first == last &&
		strncmp(line, "Silent Key ", 11) == 0 && !strchr(line, '$');
}

int fvwm_aether_restart_pending(void);
void aether_restart_progress(unsigned step);
void fvwm_aether_restart_progress(enum aether_restart_step step);
int aether_restart_reserve(void);
int aether_restart_write(const void *, size_t);
int aether_restart_read(void *, size_t);
int aether_restart_ready(void);
_Noreturn void aether_restart_replace(void);

int fvwm_aether_restart_reserve(const char *action);
int fvwm_aether_restart_reserved(void);
int fvwm_aether_restart_load(int marker);
int fvwm_aether_restart_captured(void);
int fvwm_aether_restart_ready(void);

#endif
