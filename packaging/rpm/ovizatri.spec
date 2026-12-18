# RPM spec for Fedora. Repackages the release tarball from scripts/build.sh.
# Build: copy the tarball, .desktop, .metainfo.xml and LICENSE into one dir, then
#   rpmbuild -bb packaging/rpm/ovizatri.spec --define "_sourcedir <that dir>" \
#          --define "ovz_version 1.0a1" --define "ovz_arch x86_64"
%global debug_package %{nil}
%global __provides_exclude_from ^%{_libdir}/ovizatri/.*$
# Libraries bundled in %{_libdir}/ovizatri must not become package requirements.
%global __requires_exclude ^(libxul|libmoz[a-z0-9]*|liblgpllibs|libgkcodecs|libonnxruntime|libnss3|libnssutil3|libsmime3|libssl3|libplc4|libplds4|libnspr4|libsoftokn3|libfreeblpriv3|libipcclientcerts|libosclientcerts)\.so.*$

Name:           ovizatri
Version:        %(echo %{ovz_version} | tr -d '-' | sed 's/a/~a/')
# Build timestamp (set by scripts/package.sh), so each build is a newer update.
Release:        %{?ovz_release}%{!?ovz_release:1}%{?dist}
Summary:        A light, private web browser (অভিযাত্রী)
License:        MPL-2.0 AND GPL-3.0-or-later
URL:            https://ovizatri.prithusanyal.com
Vendor:         Pixel-ICT
Packager:       Prithu Sanyal (Pixel-ICT)
Source0:        ovizatri-%{ovz_version}.%{ovz_arch}.tar.xz
Source1:        com.prithusanyal.Ovizatri.desktop
Source2:        com.prithusanyal.Ovizatri.metainfo.xml
Source3:        LICENSE
# packaging/icons/hicolor from the repo, packed by the CI step.
Source4:        ovizatri-icons.tar
Source5:        ovizatri-launcher.sh
ExclusiveArch:  x86_64 aarch64

Requires:       gtk3
Requires:       dbus-glib
Requires:       hicolor-icon-theme
Recommends:     google-noto-sans-bengali-fonts

%description
Ovizatri (অভিযাত্রী, "explorer") is a web browser built on Firefox ESR and
LibreWolf's privacy patches: light on memory, ad blocking built in,
encrypted DNS, no telemetry, in English and Bengali. Not affiliated with
Mozilla or LibreWolf.

%prep
%setup -q -n ovizatri
cp %{SOURCE3} .

%build

%install
mkdir -p %{buildroot}%{_libdir}/ovizatri %{buildroot}%{_bindir}
cp -a . %{buildroot}%{_libdir}/ovizatri/
rm -f %{buildroot}%{_libdir}/ovizatri/LICENSE
# Launcher script: moves 1.0a1 profiles from ~/.librewolf to ~/.ovizatri.
sed "s#@LIBDIR@#%{_libdir}/ovizatri#" %{SOURCE5} > %{buildroot}%{_bindir}/ovizatri
chmod 755 %{buildroot}%{_bindir}/ovizatri
install -Dm644 %{SOURCE1} %{buildroot}%{_datadir}/applications/com.prithusanyal.Ovizatri.desktop
install -Dm644 %{SOURCE2} %{buildroot}%{_datadir}/metainfo/com.prithusanyal.Ovizatri.metainfo.xml
# Icons come from the repo (same set as the .deb), not from the tarball.
mkdir -p %{buildroot}%{_datadir}/icons
tar -xf %{SOURCE4} -C %{buildroot}%{_datadir}/icons
find %{buildroot}%{_datadir}/icons -name ovizatri.png -execdir mv {} com.prithusanyal.Ovizatri.png \;
find %{buildroot}%{_datadir}/icons -name 'ovizatri*.svg' | while read f; do
  case "$f" in
    *-symbolic.svg) mv "$f" "$(dirname "$f")/com.prithusanyal.Ovizatri-symbolic.svg" ;;
    *) mv "$f" "$(dirname "$f")/com.prithusanyal.Ovizatri.svg" ;;
  esac
done

%files
%license LICENSE
%{_libdir}/ovizatri/
%{_bindir}/ovizatri
%{_datadir}/applications/com.prithusanyal.Ovizatri.desktop
%{_datadir}/metainfo/com.prithusanyal.Ovizatri.metainfo.xml
%{_datadir}/icons/hicolor/*/apps/com.prithusanyal.Ovizatri*

%changelog
* Thu Dec 10 2026 Prithu Sanyal - 1.0~a1-1
- First Linux alpha, based on Firefox ESR 153.9
