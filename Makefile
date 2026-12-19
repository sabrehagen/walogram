.POSIX:

PREFIX ?= /usr/local

install:
	mkdir -p ${DESTDIR}${PREFIX}/bin
	cp -f walogram ${DESTDIR}${PREFIX}/bin/walogram
	chmod 755 ${DESTDIR}${PREFIX}/bin/walogram

uninstall:
	rm -f ${DESTDIR}${PREFIX}/bin/walogram

test:
	python3 -m unittest discover -s tests -v

.PHONY: install uninstall test
