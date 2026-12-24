/* SPDX-License-Identifier: BSD-2-Clause */
#include <assert.h>
#include "terminal-state.h"
#include "terminal-font.h"

static void feed(struct terminal *t, const char *text)
{
    while (*text)
        terminal_byte(t, *text++);
}

static void test_paste_controls(void)
{
    struct terminal a = {0}, b = {0};
    terminal_size(&a, 32, 2);
    terminal_size(&b, 32, 2);
    feed(&a, "zsh% \033[?20");
    feed(&b, "other[?2004h");
    terminal_size(&a, 33, 2);
    feed(&a, "04hprint ok\033[?2004l\r\nok");
    assert(!memcmp(a.cells[0], "zsh% print ok ", 14));
    assert(!memcmp(a.cells[1], "ok ", 3));
    assert(a.x == 2 && a.y == 1);
    assert(!memcmp(b.cells[0], "other[?2004h ", 13));

    /* A near miss must leave the next escape available for a new match. */
    feed(&a, "\033[?2004x\033[?\033[?2004h\033[?2004l!");
    assert(!memcmp(a.cells[1], "ok[?2004x[?! ", 13));
    assert(a.x == 12 && a.y == 1);
    feed(&a, "\033[?2004\rA");
    assert(a.cells[1][0] == 'A' && a.x == 1);
    assert(!memcmp(&a.cells[1][12], "[?2004", 6));
}

int main(void)
{
    test_paste_controls();
    struct {
        unsigned before;
        struct terminal t;
        unsigned after;
    } box = {0};
    box.before = 0x1234;
    box.after = 0x5678;
    struct terminal *t = &box.t;
    for (unsigned i = 1; i <= 64; ++i)
        assert(terminal_enqueue(t, i));
    assert(!terminal_enqueue(t, 65));
    terminal_size(t, 20, 4);
    assert(terminal_front(t) == 1);
    for (unsigned i = 1; i <= 64; ++i) {
        assert(terminal_front(t) == i);
        terminal_ack(t);
    }
    assert(!terminal_front(t));
    terminal_size(t, 4, 2);
    const char *s = "aBc\rX\bY\nZ";
    while (*s)
        terminal_byte(t, *s++);
    assert(!memcmp(t->cells[0], "YBc ", 4));
    assert(!memcmp(t->cells[1], " Z  ", 4));
    terminal_byte(t, '\r');
    for (unsigned i = 0; i < 4; ++i)
        terminal_byte(t, 'q');
    assert(!memcmp(t->cells[0], "qqqq", 4));
    assert(!memcmp(t->cells[1], "    ", 4));
    assert(t->x == 0 && t->y == 1);
    terminal_size(t, 2, 1);
    terminal_size(t, 4, 2);
    assert(!memcmp(t->cells[0], "qq  ", 4));
    assert(!memcmp(t->cells[1], "    ", 4));
    terminal_byte(t, '\t');
    assert(t->x == 0 && t->y == 1);
    terminal_byte(t, 255);
    assert(t->cells[1][0] == '?');
    assert(terminal_key(t, 38, 0) == 'a' + 1);
    assert(terminal_key(t, 38, 1) == 'A' + 1);
    assert(terminal_key(t, 54, 4) == 4); /* Ctrl-C -> byte3+1. */
    assert(terminal_key(t, 10, 1) == '!' + 1);
    assert(terminal_key(t, 22, 0) == 128); /* Backspace -> DEL. */
    assert(terminal_key(t, 36, 0) == 14);  /* Return -> CR. */
    assert(terminal_key(t, 111, 0) == 0);  /* No advertised arrow sequences. */
    assert(terminal_key(t, 66, 0) == 0);
    assert(terminal_key(t, 38, 0) == 'A' + 1);
    assert(terminal_key(t, 38, 1) == 'a' + 1);
    assert(terminal_key(t, 65, 4) == 1); /* Ctrl-Space -> NUL. */
    for (unsigned ch = 33; ch < 127; ++ch) {
        unsigned bits = 0;
        for (unsigned y = 0; y < 7; ++y)
            bits |= terminal_font[ch - 32][y];
        assert(bits && !(bits & ~31U));
    }
    terminal_size(t, 0, 0);
    assert(t->cols == 1 && t->rows == 1);
    terminal_byte(t, '!');
    terminal_size(t, 999, 999);
    assert(t->cols == TERM_COLS && t->rows == TERM_ROWS);
    for (unsigned i = 0; i < 13000; ++i)
        terminal_byte(t, 'a' + i % 26);
    assert(t->x < t->cols && t->y < t->rows);
    assert(box.before == 0x1234 && box.after == 0x5678);
    return 0;
}
