.POSIX:

PREFIX ?= /usr/local

install:
	install -Dm755 walogram ${DESTDIR}${PREFIX}/bin/walogram
	install -Dm644 colors.wt-constants ${DESTDIR}${PREFIX}/share/walogram/colors.wt-constants

uninstall:
	rm -f ${DESTDIR}${PREFIX}/bin/walogram
	rm -rf ${DESTDIR}${PREFIX}/share/walogram

.PHONY: install uninstall
