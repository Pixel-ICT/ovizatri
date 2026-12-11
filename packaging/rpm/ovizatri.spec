# RPM spec for Fedora. Repackages the release tarball from scripts/build.sh.
# Build: copy the tarball, .desktop, .metainfo.xml and LICENSE into one dir, then
#   rpmbuild -bb packaging/rpm/ovizatri.spec --define "_sourcedir <that dir>" \
#          --define "ovz_version 1.0a1" --define "ovz_arch x86_64"
%global debug_package %{nil}
%global __provides_exclude_from ^%{_libdir}/ovizatri/.*$
%global __requires_exclude ^(libmozgtk|libxul|liblgpllibs|libmozsqlite3|libmozavutil|libnss3|libnssutil3|libsmime3|libssl3|libplc4|libplds4|libnspr4|libsoftokn3|libfreeblpriv3|libgkcodecs|libipcclientcerts|libmozwayland|libosclientcerts).*$

Name:           ovizatri
Version:        %(echo %{ovz_version} | tr -d '-' | sed 's/a/~a/')
Release:        1%{?dist}
Summary:        A light, private web browser (অভিযাত্রী)
License:        MPL-2.0 AND GPL-3.0-or-later
URL:            https://ovizatri.prithusanyal.com
Source0:        ovizatri-%{ovz_version}.%{ovz_arch}.tar.xz
Source1:        com.prithusanyal.Ovizatri.desktop
Source2:        com.prithusanyal.Ovizatri.metainfo.xml
Source3:        LICENSE
ExclusiveArch:  x86_64 aarch64

Requires:       gtk3
Requires:       dbus-glib
Requires:       hicolor-icon-theme
Recommends:     google-noto-sans-bengali-fonts

%description
Ovizatri (অভিযাত্রী, "explorer") is a web browser built on Firefox ESR and
LibreWolf's privacy patches: light on memory, uBlock Origin built in,
encrypted DNS, no telemetry, in English and Bengali.

%prep
%setup -q -n ovizatri
cp %{SOURCE3} .

%build

%install
mkdir -p %{buildroot}%{_libdir}/ovizatri %{buildroot}%{_bindir}
cp -a . %{buildroot}%{_libdir}/ovizatri/
rm -f %{buildroot}%{_libdir}/ovizatri/LICENSE
ln -s %{_libdir}/ovizatri/ovizatri %{buildroot}%{_bindir}/ovizatri
install -Dm644 %{SOURCE1} %{buildroot}%{_datadir}/applications/com.prithusanyal.Ovizatri.desktop
install -Dm644 %{SOURCE2} %{buildroot}%{_datadir}/metainfo/com.prithusanyal.Ovizatri.metainfo.xml
# The Firefox tarball ships these icon sizes.
for size in 16 32 48 64 128; do
  install -Dm644 browser/chrome/icons/default/default${size}.png \
    %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps/com.prithusanyal.Ovizatri.png
done

%files
%license LICENSE
%{_libdir}/ovizatri/
%{_bindir}/ovizatri
%{_datadir}/applications/com.prithusanyal.Ovizatri.desktop
%{_datadir}/metainfo/com.prithusanyal.Ovizatri.metainfo.xml
%{_datadir}/icons/hicolor/*/apps/com.prithusanyal.Ovizatri.png

%changelog
* Thu Dec 10 2026 Prithu Sanyal - 1.0~a1-1
- First Linux alpha, based on Firefox ESR 153.9
