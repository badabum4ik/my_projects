#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
  if (argc != 2) {
    fputs("usage: DO <health|version>\n", stderr);
    return EXIT_FAILURE;
  }
  if (strcmp(argv[1], "health") == 0) {
    puts("status=ok");
    return EXIT_SUCCESS;
  }
  if (strcmp(argv[1], "version") == 0) {
    puts("portfolio-demo 1.0");
    return EXIT_SUCCESS;
  }
  fputs("unknown command\n", stderr);
  return EXIT_FAILURE;
}
