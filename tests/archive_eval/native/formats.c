/* This program is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 */

#include "config.h"

#include <archive.h>
#include <archive_entry.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* No input archive. Emit one fixed member to an independent reader. */
static bool emit_fixture(bool zip)
{
	struct archive *writer = archive_write_new();
	struct archive_entry *entry = archive_entry_new();
	unsigned char data[4096];
	const unsigned char body[] = {0, 1, 127, 128, 255};
	size_t used = 0;
	bool ok = false;

	if (!writer || !entry)
	{
		goto done;
	}
	if (zip)
	{
		if (archive_write_set_format_zip(writer) != ARCHIVE_OK ||
		    archive_write_zip_set_compression_store(writer) != ARCHIVE_OK)
		{
			goto done;
		}
	}
	else if (archive_write_set_format_ustar(writer) != ARCHIVE_OK)
	{
		goto done;
	}
	if (archive_write_set_bytes_per_block(writer, 0) != ARCHIVE_OK ||
	    archive_write_open_memory(writer, data, sizeof(data), &used)
		    != ARCHIVE_OK)
	{
		goto done;
	}
	archive_entry_set_pathname(entry, "data/bytes.bin");
	archive_entry_set_filetype(entry, AE_IFREG);
	archive_entry_set_perm(entry, 0600);
	archive_entry_set_size(entry, sizeof(body));
	archive_entry_set_mtime(entry, 315532800, 0);
	ok = archive_write_header(writer, entry) == ARCHIVE_OK &&
		archive_write_data(writer, body, sizeof(body)) ==
			(la_ssize_t)sizeof(body) &&
		archive_write_finish_entry(writer) == ARCHIVE_OK &&
		archive_write_close(writer) == ARCHIVE_OK;
done:
	archive_entry_free(entry);
	if (writer && archive_write_free(writer) != ARCHIVE_OK)
	{
		return false;
	}
	return ok && used > 0 && used <= sizeof(data) &&
		fwrite(data, 1, used, stdout) == used && fflush(stdout) == 0;
}

int main(int argc, char **argv)
{
	if (argc != 2 || (strcmp(argv[1], "ustar") && strcmp(argv[1], "zip")) ||
	    ARCHIVE_VERSION_NUMBER != 3007002 ||
	    archive_version_number() != ARCHIVE_VERSION_NUMBER)
	{
		return EXIT_FAILURE;
	}
	return emit_fixture(strcmp(argv[1], "zip") == 0) ?
		EXIT_SUCCESS : EXIT_FAILURE;
}
