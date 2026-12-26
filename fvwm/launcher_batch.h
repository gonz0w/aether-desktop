#ifndef FVWM_LAUNCHER_BATCH_H
#define FVWM_LAUNCHER_BATCH_H

#include <stdbool.h>
#include <stdlib.h>

/* One application page, fixed navigation, title and popdown hook. */
#define LAUNCHER_MAX_ROWS 48
#define LAUNCHER_MENU_NAME "SlateLauncherMenu"

struct launcher_row
{
	char *label;
	char *action;
	bool literal;
	bool greyed;
};

struct launcher_batch
{
	size_t count;
	bool recreate;
	bool rejected;
	struct launcher_row rows[LAUNCHER_MAX_ROWS];
};

static inline void launcher_batch_free(struct launcher_batch *batch)
{
	size_t i;

	if (batch == NULL)
	{
		return;
	}
	for (i = 0; i < batch->count; i++)
	{
		free(batch->rows[i].label);
		free(batch->rows[i].action);
	}
	free(batch);
}

#endif
