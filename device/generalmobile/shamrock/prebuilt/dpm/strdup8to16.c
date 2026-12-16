typedef unsigned short char16_t;
typedef unsigned long size_t;
extern void* malloc(size_t);
extern size_t strlen(const char*);

char16_t* strdup8to16(const char* str) {
    if (!str) return 0;
    size_t n = strlen(str);
    char16_t* out = (char16_t*)malloc((n + 1) * sizeof(char16_t));
    if (!out) return 0;
    const unsigned char* s = (const unsigned char*)str;
    size_t i = 0, j = 0;
    while (i < n) {
        unsigned int c = s[i++];
        unsigned int cp;
        if (c < 0x80) {
            cp = c;
        } else if ((c & 0xE0) == 0xC0 && i < n) {
            cp = ((c & 0x1F) << 6) | (s[i++] & 0x3F);
        } else if ((c & 0xF0) == 0xE0 && i + 1 < n) {
            cp = ((c & 0x0F) << 12) | ((s[i] & 0x3F) << 6) | (s[i + 1] & 0x3F);
            i += 2;
        } else if ((c & 0xF8) == 0xF0 && i + 2 < n) {
            cp = ((c & 0x07) << 18) | ((s[i] & 0x3F) << 12) | ((s[i + 1] & 0x3F) << 6) | (s[i + 2] & 0x3F);
            i += 3;
        } else {
            cp = 0xFFFD;
        }
        if (cp <= 0xFFFF) {
            out[j++] = (char16_t)cp;
        } else {
            cp -= 0x10000;
            out[j++] = (char16_t)(0xD800 + (cp >> 10));
            out[j++] = (char16_t)(0xDC00 + (cp & 0x3FF));
        }
    }
    out[j] = 0;
    return out;
}

char* strndup16to8(const char16_t* str, size_t n) {
    if (!str) return 0;
    char* out = (char*)malloc(n * 3 + 4);
    if (!out) return 0;
    size_t j = 0;
    for (size_t i = 0; i < n && str[i]; i++) {
        unsigned int cp = (unsigned short)str[i];
        if (cp >= 0xD800 && cp <= 0xDBFF && i + 1 < n) {
            unsigned int lo = (unsigned short)str[i + 1];
            if (lo >= 0xDC00 && lo <= 0xDFFF) {
                cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
                i++;
            }
        }
        if (cp < 0x80) {
            out[j++] = (char)cp;
        } else if (cp < 0x800) {
            out[j++] = (char)(0xC0 | (cp >> 6));
            out[j++] = (char)(0x80 | (cp & 0x3F));
        } else if (cp < 0x10000) {
            out[j++] = (char)(0xE0 | (cp >> 12));
            out[j++] = (char)(0x80 | ((cp >> 6) & 0x3F));
            out[j++] = (char)(0x80 | (cp & 0x3F));
        } else {
            out[j++] = (char)(0xF0 | (cp >> 18));
            out[j++] = (char)(0x80 | ((cp >> 12) & 0x3F));
            out[j++] = (char)(0x80 | ((cp >> 6) & 0x3F));
            out[j++] = (char)(0x80 | (cp & 0x3F));
        }
    }
    out[j] = 0;
    return out;
}
