PREFIX := /usr/share

#install by default
all: install

install:
	install -Dm644 ./LICENSE "$(PREFIX)/licenses/walogram/LICENSE"
	install -Dm755 ./walogram "$(PREFIX)/walogram/walogram"
	install -Dm644 ./colors.wt-constants "$(PREFIX)/walogram/colors.wt-constants"
	rm -f $(PREFIX)/walogram/.shortcut
	echo "/bin/sh -c \"$(PREFIX)/walogram/walogram \$$*\"" >> $(PREFIX)/walogram/.shortcut
	chmod 755 $(PREFIX)/walogram/.shortcut
	install -Dm755 $(PREFIX)/walogram/.shortcut "/usr/bin/walogram"

uninstall:
	rm -rf "$(PREFIX)/licenses/walogram"
	rm -rf "$(PREFIX)/walogram"
	rm -f "/usr/bin/walogram"

.PHONY: all install uninstall
