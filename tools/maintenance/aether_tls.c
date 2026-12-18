/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"

/* The Aether application loader requires initialized TLS even in a
 * single-threaded program. Retain this word at the native link only. */
_Thread_local unsigned fvwm_aether_tls = 1;
