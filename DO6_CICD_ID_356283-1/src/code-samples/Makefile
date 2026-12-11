CC = cc
CFLAGS = -Wall -Wextra -Werror -std=c11

.PHONY: all clean
all: DO

DO: main.c
	$(CC) $(CFLAGS) $< -o $@

clean:
	rm -f DO
