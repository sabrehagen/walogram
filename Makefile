.POSIX:

VERSION = 1.2.1
PREFIX ?= /usr/local
MANPREFIX ?= ${PREFIX}/share/man

install:
	mkdir -p ${DESTDIR}${PREFIX}/bin
	sed "s/VERSION/${VERSION}/g" < walogram > ${DESTDIR}${PREFIX}/bin/walogram
	chmod 755 ${DESTDIR}${PREFIX}/bin/walogram
	mkdir -p ${DESTDIR}${MANPREFIX}/man1
	sed "s/VERSION/${VERSION}/g" < walogram.1 > ${DESTDIR}${MANPREFIX}/man1/walogram.1
	chmod 644 ${DESTDIR}${MANPREFIX}/man1/walogram.1
	install -Dm644 colors.wt-constants ${DESTDIR}${PREFIX}/share/walogram/colors.wt-constants

uninstall:
	rm -f ${DESTDIR}${PREFIX}/bin/walogram ${DESTDIR}${MANPREFIX}/man1/walogram.1
	rm -rf ${DESTDIR}${PREFIX}/share/walogram

.PHONY: install uninstall
