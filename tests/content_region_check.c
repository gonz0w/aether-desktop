/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <sys/stat.h>
#include <elf.h>
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

/* Manual guest fixture only. The launcher owns one fresh private directory,
 * one synthetic child and its wait record. Never export core contents. */
#define CORE_LIMIT (32 * 1024 * 1024)
#if defined(__aarch64__)
#define MACHINE_ID EM_AARCH64
#elif defined(__x86_64__)
#define MACHINE_ID EM_X86_64
#else
#error Unsupported regional qualification architecture
#endif

struct pages {
	uint64_t ordinary, protected, size;
};

static bool read_at(int fd, void *data, size_t length, uint64_t offset)
{
	return pread(fd, data, length, (off_t)offset) == (ssize_t)length;
}

static bool check_core(int fd, uint64_t length, struct pages pages)
{
	Elf64_Ehdr header;
	unsigned char sample[65536];
	uint64_t data_offset = 0;
	bool note = false;

	if (!pages.size || pages.size > sizeof(sample) ||
		pages.ordinary == pages.protected || !pages.ordinary ||
		!pages.protected || pages.ordinary % pages.size ||
		pages.protected % pages.size ||
		pages.ordinary > UINT64_MAX - pages.size ||
		pages.protected > UINT64_MAX - pages.size ||
		length < sizeof(header) || length >= CORE_LIMIT ||
		!read_at(fd, &header, sizeof(header), 0) ||
		memcmp(header.e_ident, "\177ELF", 4) ||
		header.e_ident[EI_CLASS] != ELFCLASS64 ||
		header.e_ident[EI_DATA] != ELFDATA2LSB ||
		header.e_ident[EI_VERSION] != EV_CURRENT ||
		header.e_version != EV_CURRENT || header.e_type != ET_CORE ||
		header.e_machine != MACHINE_ID ||
		header.e_ehsize != sizeof(header) ||
		header.e_phentsize != sizeof(Elf64_Phdr) ||
		!header.e_phnum || header.e_phnum > 4096 ||
		header.e_phoff < sizeof(header) || header.e_phoff > length ||
		header.e_phnum > (length - header.e_phoff) / sizeof(Elf64_Phdr))
		return false;

	uint64_t offset = header.e_phoff;
	uint64_t end = offset + header.e_phnum * sizeof(Elf64_Phdr);

	for (unsigned i = 0; i < header.e_phnum; i++)
	{
		Elf64_Phdr part;

		if (!read_at(fd, &part, sizeof(part), offset))
			return false;
		offset += sizeof(part);
		if (!part.p_filesz)
			continue;
		if (part.p_offset < end || part.p_offset > length ||
			part.p_filesz > length - part.p_offset)
			return false;
		if (part.p_type == PT_NOTE)
			note = true;
		if (part.p_type != PT_LOAD)
			continue;
		if (part.p_filesz > part.p_memsz ||
			part.p_memsz > UINT64_MAX - part.p_vaddr)
			return false;
		/* An excluded region can still have a virtual address range.
		 * Only the file-backed extent represents stored bytes. */
		uint64_t last = part.p_vaddr + part.p_filesz;

		if (part.p_vaddr < pages.protected + pages.size &&
			last > pages.protected)
			return false;
		if (last <= pages.ordinary ||
			part.p_vaddr >= pages.ordinary + pages.size)
			continue;
		if (data_offset || part.p_vaddr > pages.ordinary ||
			last < pages.ordinary + pages.size ||
			(part.p_flags & (PF_R | PF_W)) != (PF_R | PF_W))
			return false;
		data_offset = part.p_offset + (pages.ordinary - part.p_vaddr);
	}
	if (!note || !data_offset ||
		!read_at(fd, sample, pages.size, data_offset))
		return false;
	for (size_t i = 0; i < pages.size; i++)
		if (sample[i] != 0x53)
			return false;
	return true;
}

static bool self_test(void)
{
	struct pages pages = {8192, 16384, 4096};
	Elf64_Ehdr header = {
		.e_ident = {0x7f, 'E', 'L', 'F', ELFCLASS64, ELFDATA2LSB,
			EV_CURRENT},
		.e_type = ET_CORE, .e_version = EV_CURRENT,
		.e_machine = MACHINE_ID, .e_ehsize = sizeof(header),
		.e_phoff = sizeof(header), .e_phentsize = sizeof(Elf64_Phdr),
		.e_phnum = 3};
	Elf64_Phdr parts[] = {
		{.p_type = PT_NOTE, .p_offset = 1024, .p_filesz = 16},
		{.p_type = PT_LOAD, .p_flags = PF_R | PF_W, .p_offset = 4096,
			.p_vaddr = pages.ordinary, .p_memsz = 4096, .p_filesz = 4096},
		{.p_type = PT_LOAD, .p_flags = PF_R | PF_W, .p_offset = 8192,
			.p_vaddr = pages.protected, .p_memsz = 4096}};
	unsigned char sample[4096];
	FILE *file = tmpfile();
	bool ok = false;

	if (!file)
		return false;
	int fd = fileno(file);

	memset(sample, 0x53, sizeof(sample));
	if (pwrite(fd, &header, sizeof(header), 0) != sizeof(header) ||
		pwrite(fd, parts, sizeof(parts), sizeof(header)) != sizeof(parts) ||
		pwrite(fd, sample, sizeof(sample), 4096) != sizeof(sample) ||
		pwrite(fd, sample, sizeof(sample), 8192) != sizeof(sample) ||
		!check_core(fd, 12288, pages) || check_core(fd, 8191, pages))
		goto done;
	parts[2].p_filesz = 1;
	if (pwrite(fd, parts, sizeof(parts), sizeof(header)) != sizeof(parts) ||
		check_core(fd, 12288, pages))
		goto done;
	parts[2].p_filesz = 0;
	parts[1].p_filesz = 0;
	if (pwrite(fd, parts, sizeof(parts), sizeof(header)) != sizeof(parts) ||
		check_core(fd, 12288, pages))
		goto done;
	parts[1].p_filesz = 4096;
	sample[4095] = 0;
	ok = pwrite(fd, parts, sizeof(parts), sizeof(header)) == sizeof(parts) &&
		pwrite(fd, sample, sizeof(sample), 4096) == sizeof(sample) &&
		!check_core(fd, 12288, pages);
done:
	return fclose(file) == 0 && ok;
}

static bool read_ready(struct pages *pages)
{
	char line[256], *next;
	uint64_t values[6];

	if (!fgets(line, sizeof(line), stdin) ||
		strncmp(line, "region-v1 ", 10) || getchar() != EOF || ferror(stdin))
		return false;
	next = line + 10;
	for (unsigned i = 0; i < 6; i++)
	{
		if (*next < '0' || *next > '9')
			return false;
		errno = 0;
		values[i] = strtoull(next, &next, 10);
		if (errno || *next++ != (i == 5 ? '\n' : ' '))
			return false;
	}
	*pages = (struct pages){values[3], values[4], values[2]};
	return !*next && values[0] && values[1] == getuid() &&
		values[2] == (uint64_t)sysconf(_SC_PAGESIZE) &&
		values[5] == SIGABRT;
}

int main(int argc, char **argv)
{
	struct stat dir, file;
	struct pages pages;

	if (argc == 2 && !strcmp(argv[1], "--self-test"))
		return self_test() ? 0 : 1;
	if (argc != 2 || strcmp(argv[1], "--private-synthetic-region") ||
		!getuid() || geteuid() != getuid() || stat(".", &dir) ||
		dir.st_uid != getuid() || (dir.st_mode & 0777) != 0700 ||
		!read_ready(&pages))
		return 2;
#ifdef __linux__
	const char *name = "core";
#else
	const char *name = "region.core";
#endif
	int fd = open(name, O_RDONLY | O_NOFOLLOW | O_NONBLOCK);

	if (fd < 0)
		return 3;
	bool valid = fstat(fd, &file) == 0 && S_ISREG(file.st_mode) &&
		file.st_uid == getuid() && file.st_nlink == 1 &&
		!(file.st_mode & 0077) && file.st_size > 0 &&
		check_core(fd, (uint64_t)file.st_size, pages);

	if (close(fd) || !valid)
		return 4;
	return printf("core=%jd page=%" PRIu64 " control=present "
		"protected=excluded\n", (intmax_t)file.st_size, pages.size) < 0;
}
