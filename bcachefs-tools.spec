Summary:	Userspace tools for bcachefs
Summary(pl.UTF-8):	Narzędzia przestrzeni użytkownika do bcachefs
Name:		bcachefs-tools
Version:	1.39.7
Release:	1
License:	GPL v2+
Group:		Applications/System
Source0:	https://evilpiepirate.org/bcachefs-tools/%{name}-vendored-%{version}.tar.zst
# Source0-md5:	cfefdf013edca1aaaa9f23012bcb066d
Patch0:		rust-target.patch
Patch1:		bi_offset.patch
URL:		https://bcachefs.org/
BuildRequires:	cargo
BuildRequires:	clang
%ifnarch x32
BuildRequires:	clang-devel
%else
BuildRequires:	clang-devel(x86-64)
%endif
# -std=gnu11
BuildRequires:	gcc >= 6:4.7
BuildRequires:	keyutils-devel
BuildRequires:	libaio-devel
BuildRequires:	libblkid-devel
BuildRequires:	libfuse3-devel >= 3.7
BuildRequires:	libsodium-devel
BuildRequires:	libunwind-devel
BuildRequires:	libuuid-devel
BuildRequires:	llvm-devel
BuildRequires:	lz4-devel
BuildRequires:	pkgconfig
BuildRequires:	rpmbuild(macros) >= 2.012
BuildRequires:	rust >= 1.85
BuildRequires:	systemd-devel
BuildRequires:	tar >= 1:1.22
BuildRequires:	udev-devel
BuildRequires:	userspace-rcu-devel
BuildRequires:	zlib-devel
BuildRequires:	zstd
BuildRequires:	zstd-devel
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%define		_sbindir	/sbin

%define		filterout_c	-fvar-tracking-assignments

%description
Bcachefs is an advanced new filesystem for Linux, with an emphasis on
reliability and robustness and the complete set of features one would
expect from a modern filesystem.

This package contains userspace tools to manage bcachefs.

%description -l pl.UTF-8
Bcachefs to nowy zaawansowany system plików dla Linuksa, kładący
nacisk na wiarygodności, solidności i kompletnym zestawie funkcji,
których można oczekiwać od nowoczesnego systemu plików.

Ten pakiet zawiera narzędzia przestrzeni użytkownika do bcachefs.

%prep
%setup -q
%patch -P0 -p1
%patch -P1 -p1

%build
export RUSTFLAGS="%{rpmrustflags}"
export PKG_CONFIG_ALLOW_CROSS=1
export BINDGEN_EXTRA_CLANG_ARGS="%{rpmcflags} %{rpmcppflags}"
%ifnarch x32
export LIBCLANG_PATH="%{_libdir}"
%else
export LIBCLANG_PATH=/usr/lib64
%endif
%{__make} \
	V=1 \
	PREFIX="%{_prefix}" \
	ROOT_SBINDIR="%{_sbindir}" \
	LIBEXECDIR="%{_libexecdir}" \
	CC="%{__cc}" \
	EXTRA_CFLAGS="%{rpmcflags}" \
	EXTRA_LDFLAGS="%{rpmldflags}" \
	CARGO="%__cargo" \
	CARGO_BUILD_ARGS="-v --release --target %rust_target" \
	CARGO_TARGET="%rust_target"

%install
rm -rf $RPM_BUILD_ROOT
install -d $RPM_BUILD_ROOT{%{_sbindir},%{_mandir}/man8}

# keep build env settings to avoid rebuilds ("dirty")
export RUSTFLAGS="%{rpmrustflags}"
export PKG_CONFIG_ALLOW_CROSS=1
export BINDGEN_EXTRA_CLANG_ARGS="%{rpmcflags} %{rpmcppflags}"
%ifnarch x32
export LIBCLANG_PATH="%{_libdir}"
%else
export LIBCLANG_PATH=/usr/lib64
%endif

%{__make} install \
	DESTDIR=$RPM_BUILD_ROOT \
	V=1 \
	PREFIX="%{_prefix}" \
	ROOT_SBINDIR="%{_sbindir}" \
	LIBEXECDIR="%{_libexecdir}" \
	CC="%{__cc}" \
	EXTRA_CFLAGS="%{rpmcflags}" \
	EXTRA_LDFLAGS="%{rpmldflags}" \
	CARGO="%__cargo" \
	CARGO_BUILD_ARGS="-v --release --target %rust_target" \
	CARGO_TARGET="%rust_target"

%clean
rm -rf $RPM_BUILD_ROOT

%files
%defattr(644,root,root,755)
%doc README.md
%attr(755,root,root) %{_sbindir}/bcachefs
%attr(755,root,root) %{_sbindir}/fsck.bcachefs
%attr(755,root,root) %{_sbindir}/fsck.fuse.bcachefs
%attr(755,root,root) %{_sbindir}/fsck.fuseblk.bcachefs
%attr(755,root,root) %{_sbindir}/mkfs.bcachefs
%attr(755,root,root) %{_sbindir}/mkfs.fuse.bcachefs
%attr(755,root,root) %{_sbindir}/mkfs.fuseblk.bcachefs
%attr(755,root,root) %{_sbindir}/mount.bcachefs
%attr(755,root,root) %{_sbindir}/mount.fuse.bcachefs
%attr(755,root,root) %{_sbindir}/mount.fuseblk.bcachefs
%{systemdunitdir}/bcachefs-wait-devices@.service
%attr(755,root,root) %{systemdunitdir}-generators/bcachefs-mount-generator
/lib/udev/rules.d/64-bcachefs.rules
%{bash_compdir}/bcachefs
%{_mandir}/man8/bcachefs.8*

# dkms subpackage?
#%{_prefix}/src/bcachefs-%{version}

# initramfs subpackage?
#%{_datadir}/initramfs-tools/hooks/bcachefs
#%{_datadir}/initramfs-tools/scripts/local-premount/bcachefs
