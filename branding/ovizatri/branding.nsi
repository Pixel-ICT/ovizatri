# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.

# NSIS branding defines for the Ovizatri Windows installer.
# BrandFullNameInternal is used for some registry and file system values
# instead of BrandFullName and typically should not be modified.
!define BrandFullNameInternal "Ovizatri"
!define BrandFullName         "Ovizatri"
!define CompanyName           "Pixel-ICT"
!define URLInfoAbout          "https://ovizatri.prithusanyal.com/"
!define HelpLink              "https://ovizatri.prithusanyal.com/help/"

; The stub installer is not built; these only need to be valid URLs.
!define URLStubDownloadX86     "https://ovizatri.prithusanyal.com/windows/"
!define URLStubDownloadAMD64   "https://ovizatri.prithusanyal.com/windows/"
!define URLStubDownloadAArch64 "https://ovizatri.prithusanyal.com/windows/"
!define URLManualDownload      "https://ovizatri.prithusanyal.com/windows/"
!define URLSystemRequirements  "https://ovizatri.prithusanyal.com/windows/"
!define Channel "esr"

# Not code-signed yet (test builds); kept for the installer scripts.
!define CertNameDownload   "Pixel-ICT"
!define CertIssuerDownload "Pixel-ICT"

# Dialog units are used so the UI displays correctly with the system's DPI
# settings. These are tweaked to look good with the en-US strings.
!define APPNAME_BMP_WIDTH_DU 159u
!define APPNAME_BMP_HEIGHT_DU 50u
!define INTRO_BLURB_WIDTH_DU "230u"
!define INTRO_BLURB_EDGE_DU "198u"
!define INTRO_BLURB_LTR_TOP_DU "16u"
!define INTRO_BLURB_RTL_TOP_DU "11u"

# UI Colors that can be customized for each channel
!define INSTALL_FOOTER_TOP_DU "-48u"
!define FOOTER_CONTROL_TEXT_COLOR_NORMAL 0x000000
!define FOOTER_CONTROL_TEXT_COLOR_FADED 0x999999
!define FOOTER_BKGRD_COLOR 0xFFFFFF
!define INSTALL_FOOTER_TEXT_COLOR 0xFFFFFF
!define INTRO_BLURB_TEXT_COLOR 0xFFFFFF
!define INSTALL_BLURB_TEXT_COLOR 0xFFFFFF
!define INSTALL_PROGRESS_TEXT_COLOR_NORMAL 0xFFFFFF
!define COMMON_TEXT_COLOR_NORMAL 0xFFFFFF
!define COMMON_TEXT_COLOR_FADED 0xA1AAB3
!define COMMON_BKGRD_COLOR 0x004E3A
