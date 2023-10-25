.POSIX:

PREFIX ?= /usr/local
MANPREFIX ?= ${PREFIX}/share/man

install:
	install -Dm755 walogram ${DESTDIR}${PREFIX}/bin/walogram
	install -Dm644 walogram.1 ${DESTDIR}${MANPREFIX}/man1/walogram.1
	install -Dm644 colors.wt-constants ${DESTDIR}${PREFIX}/share/walogram/colors.wt-constants

uninstall:
	rm -f ${DESTDIR}${PREFIX}/bin/walogram ${DESTDIR}${MANPREFIX}/man1/walogram.1
	rm -rf ${DESTDIR}${PREFIX}/share/walogram

.PHONY: install uninstall
