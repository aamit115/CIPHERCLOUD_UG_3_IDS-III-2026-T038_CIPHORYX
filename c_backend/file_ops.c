#include <stdio.h>
#include <stdlib.h>

int copy_file_c(const char *source_path, const char *dest_path) {
    FILE *src = fopen(source_path, "rb");
    if (src == NULL) return 0;

    FILE *dst = fopen(dest_path, "wb");
    if (dst == NULL) {
        fclose(src);
        return 0;
    }

    char buffer[1024];
    size_t bytes;
    while ((bytes = fread(buffer, 1, sizeof(buffer), src)) > 0) {
        fwrite(buffer, 1, bytes, dst);
    }

    fclose(src);
    fclose(dst);
    return 1;
}

int delete_file_c(const char *target_path) {
    if (remove(target_path) == 0) {
        return 1;
    }
    return 0;
}