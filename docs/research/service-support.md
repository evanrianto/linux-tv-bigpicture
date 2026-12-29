# Service support on Debian

Checked 2026-12-29. Desk research only: nothing was played on a Linux machine.

Evidence labels: **[doc]** official documentation or source code, **[user]** user or press report, **[test]** a request made for this research, **[inferred]** our reasoning, **[unverified]** not established.

## Summary

- **"Linux browsers get about 720p from Netflix and Disney+" is not a safe assumption.**
  - Netflix now documents up to **1080p** on Linux, but a February 2026 user saw 720p by default.
  - Disney+ documents a **720p** limit for all computer browsers and does not list Linux as supported. Users report only about **480p** on Linux.
- **Prime Video misses the 720p target.** Amazon documents standard definition only on Linux.
- **Google Chrome is the safest single browser.** It bundles Widevine, and every service that lists browsers lists it. Firefox is a good second choice on x86-64.
- **Only Spotify has an official Linux app,** and Spotify says it does not actively support it.
- **Embedding is possible but adds risk.** castLabs' Electron build needs no VMP signature on Linux, but services must choose to accept unverified Linux clients, and that can change.
- **No service was found to offer a TV-style web interface for desktop browsers.** YouTube has one at `youtube.com/tv`, but it turns desktop browsers away.

## Comparison

| Service | Linux officially supported? | Browsers listed | Maximum quality on Linux | Official Linux app | TV-style web interface |
|---|---|---|---|---|---|
| Netflix | Partly: listed, no guarantee, no troubleshooting | Chrome 117+, Firefox 129+, Edge 118+, Opera 92+ | 1080p [doc]; 720p by default [user] | None found | None found |
| Disney+ | Not listed | Chrome, Firefox, Edge, plus Opera or Safari, on other systems | 720p for any computer browser [doc]; about 480p [user] | None found | None found |
| YouTube | Yes for films, TV and live: "Ubuntu 10+" | Chrome, Firefox, Safari | No Linux limit found | None found | Exists, but refuses desktop browsers |
| Prime Video | Yes | Chrome, Firefox, Edge, Safari, Opera | **Standard definition** [doc] | None (apps are Windows and Mac) | None found |
| HBO Max | Not mentioned | Chrome, Firefox, Safari, Edge on Windows | 720p on the website [doc, ambiguous] | None found | None found |
| Apple TV+ | Not mentioned | Chrome, Firefox, Edge | 1080p documented for Mac, Windows and Android only | None found | None found |
| Crunchyroll | Not mentioned | Chrome 117+, Firefox 117+, Edge 117+, Safari 16.1+ | [unverified] | None found | None found |
| Spotify | App: provided, not actively supported. Web player page does not mention Linux | Chrome, Firefox, Edge, Opera, Safari | Audio: web 256 kbit/s; desktop app lists lossless | **Yes** (apt and Snap) | None found |

"None found" means no official page turned up in this research. It is not proof that none exists.

## Services

### Netflix

- [doc] Netflix works on "some computers" with Linux, but Netflix does not guarantee it or help troubleshoot it. All four listed browsers are "Up to Full HD (1080p)". ([Netflix](https://help.netflix.com/en/node/30081))
- [user] In February 2026 a Chrome-on-Linux user measured 720p, and 1080p only with a third-party extension. The same user could not play anything in Opera. ([Level1Techs](https://forum.level1techs.com/t/watch-drm-streaming-i-e-peacock-amazon-netflix-in-full-resolution/246528))
- [doc] The terms forbid circumventing or altering the service's protections or "other elements", including its interface. Forcing a higher resolution with an extension is therefore out of scope here. ([Netflix terms](https://help.netflix.com/legal/termsofuse))
- Plan and title also affect quality. The reason for the 720p result is [unverified].

### Disney+

- [doc] The requirements list Windows, macOS and ChromeOS. Linux does not appear. ([Disney+](https://help.disneyplus.com/article/disneyplus-computer-browser-requirements))
- [doc] "4K streaming is not available on computer browsers, which are limited to 720p." ([Disney+](https://help.disneyplus.com/en-GB/article/disneyplus-en-au-video-quality)) The site serves regional versions, so wording may differ by country.
- [user] A recent post reports 854×480 in Chrome and Brave on Fedora, and says Disney+ support confirmed a deliberate Linux limit. The page refused our request, so this comes from a search extract only. ([Linus Tech Tips](https://linustechtips.com/topic/1640895-disney-intentionally-limits-linux-browsers-to-480p-confirmed-by-support-my-investigation/))
- [user] A Manjaro user also reports about 480p, again read from a search extract. ([Manjaro forum](https://forum.manjaro.org/t/disney-plays-at-480p-at-max/113893))
- [user] Disney+ failed on Linux at launch in 2019 and worked after a DRM change that December. Access has depended on a server-side choice before. ([OMG! Ubuntu](https://omgubuntu.co.uk/2019/12/disney-plus-linux-support-fixed))

### YouTube

- [doc] For films, TV shows and live streams: newest Chrome, Firefox or Safari on Windows 7+, Mac OS X 10.7+ or "Ubuntu 10+". Debian is not named. ([YouTube](https://support.google.com/youtube/answer/78358?hl=en))
- No Linux resolution limit was found. The limit for purchased films is [unverified].
- [test] `https://www.youtube.com/tv` with a desktop Linux Chrome user agent returned a small page redirecting to youtube.com and recommending the device's official app. With a smart-TV user agent it returned the TV interface.
- [inferred] Using it from a desktop browser means posing as a TV. No official permission for that was found, and YouTube's terms bar circumventing parts of the service. ([YouTube terms](https://www.youtube.com/static?template=terms))

### Prime Video

- [doc] Linux is supported in the latest Chrome, Firefox, Edge, Safari or Opera, but on anything other than Windows or macOS "playback is restricted to standard definition". ([Prime Video](https://www.primevideo.com/help?nodeId=GUX9FYHU5D8LC9EJ))
- [doc] External devices need HDCP 1.4 for HD and 2.2 for UHD or HDR. On Linux the SD limit applies first. ([Prime Video](https://www.primevideo.com/help?nodeId=GU85HKX66NVFNQ9Y))
- [user] One Linux user estimates 480p to 540p from data use. ([Linux Adictos](https://en.linuxadictos.com/My-latest-failure-trying-to-play-Prime-Video-at-1080p-on-Linux.html))

### HBO Max (formerly Max)

- [doc] Recommended browsers are Chrome, Firefox, "Microsoft Edge for Windows" and Safari. Linux is not mentioned. ([HBO Max](https://help.hbomax.com/us/Answer/Detail/000002521))
- [doc, ambiguous] The same page says "The highest resolution supported at HBOMax.com is 720p". It appears under *display* resolution, so it may not describe the stream itself.
- [user] A 2025 bug gave sound without picture in some Firefox versions, including on Ubuntu. The reporter later said it was fixed. ([Mozilla bug 1982568](https://bugzilla.mozilla.org/show_bug.cgi?id=1982568))
- Current playback and quality on Linux are [unverified].

### Apple TV+

- [doc] Chrome, Firefox and Edge get up to 1080p "on a Mac, Windows PC, or Android". Linux is not mentioned. ([Apple](https://support.apple.com/en-us/119599))
- An Apple guide page seen in search results said any browser works, but it now returns 404, so it is not relied on here.
- Playback and quality on Linux are [unverified].

### Crunchyroll

- [doc, search extract] Works best on Chrome, Firefox or Edge 117+, or Safari 16.1+. ([Crunchyroll](https://help.crunchyroll.com/hc/en-us/articles/204537599-Basic-Video-Help-Browser-Streaming))
- [doc, search extract] Quality choices are Highest, Moderate and Data Saver, not fixed resolutions. ([Crunchyroll](https://help.crunchyroll.com/hc/en-us/articles/36816426440980-Video-quality-and-resolutions-available))
- Both links redirected to the help home page when opened, so the full text was not read.
- [user] A 2025 thread reports playback failing in Edge on Linux because Widevine was unavailable. ([Microsoft Q&A](https://learn.microsoft.com/en-us/answers/a/2017661))
- Linux support and maximum resolution are [unverified].

### Spotify

- [doc] The Linux app comes from Spotify's Debian/Ubuntu apt repository or Snap. Its engineers work on it "in their spare time" and it is "currently not a platform that we actively support". ([Spotify for Linux](https://www.spotify.com/us/download/linux/))
- [doc] The web player supports Chrome, Firefox, Edge, Opera and Safari releases from the last 30 months, and needs Widevine. ([Spotify](https://support.spotify.com/us/article/web-player-help/))
- [doc] Web player: 128 kbit/s AAC free, 256 kbit/s Premium. Desktop: about 320 kbit/s and lossless are also listed. Whether the Linux build has lossless is [unverified]. ([Spotify](https://support.spotify.com/us/article/audio-quality/))

## What limits quality

- **Widevine level.**
  - [user] Third-party guides consistently describe desktop Linux as L3, the software-only level. ([Bunny](https://docs.bunny.net/stream/widevine-security-levels)) No Google page stating this for Linux was found.
  - [inferred] L3 does not itself mean one resolution: Netflix documents 1080p on Linux while Prime Video documents SD. Each service sets its own limit.
- **VMP (Verified Media Path).** [doc] The Linux Widevine module does not support VMP. ([castLabs EVS](https://github.com/castlabs/electron-releases/wiki/EVS)) A service can therefore treat Linux as unverified and refuse or downgrade it.
- **HDCP.** Matters for HD from Prime Video in general. No service was found to name it as the Linux limit.
- **Codec.** H.264 needs proprietary codecs, which some embedded builds leave out (see Qt below). No service was found to name a codec as its Linux limit.

## Full browsers

| Browser | Finding |
|---|---|
| Google Chrome | [doc] Supports Debian 10+ on Intel or ARM. ([Google](https://support.google.com/chrome/a/answer/7100626)) Widevine is enabled and bundled in Chrome builds. ([Chromium source](https://github.com/chromium/chromium/blob/main/third_party/widevine/cdm/widevine.gni)) |
| Chromium | [doc] Widevine is off by default in the same source file, so a distribution build may lack it. Debian's package was not checked. |
| Firefox | [doc] Downloads and enables Widevine by default. Linux support is listed as x64 only. ([Mozilla](https://support.mozilla.org/en-US/kb/enable-drm)) |
| Edge | [user] A March 2025 forum answer said Widevine was not available in Edge on Linux. ([Microsoft Q&A](https://learn.microsoft.com/en-us/answers/a/2017661)) Its status today is [unverified], although Netflix still lists it. |

## Embedded browsers

| Option | Widevine on Linux | Conditions |
|---|---|---|
| Stock Electron | [doc] Only in builds compiled with Widevine support ([Electron](https://github.com/electron/electron/blob/main/docs/tutorial/testing-widevine-cdm.md)) | Use castLabs' build |
| castLabs Electron (ECS) | [doc] Yes, without VMP ([README](https://github.com/castlabs/electron-releases)) | See below |
| CEF | [doc] Enabled in its build settings ([CEF source](https://github.com/chromiumembedded/cef/blob/master/tools/gn_args.py)); downloaded after start-up and, on Linux, usable after a restart ([CEF issue 3149](https://github.com/chromiumembedded/cef/issues/3149)) | H.264 support in standard builds [unverified] |
| Qt WebEngine | [doc] Works if Widevine is already installed, for example from Chrome; not shipped with Qt ([Qt](https://doc.qt.io/qt-6/qtwebengine-features.html)) | H.264 must be enabled when Qt is built; Debian's build not checked |
| WebKitGTK | [doc] Encrypted media is tied to experimental features and its Thunder DRM backend to developer mode ([WebKit source](https://github.com/WebKit/WebKit/blob/main/Source/cmake/OptionsGTK.cmake)) | [inferred] Unsuitable for the DRM services |

castLabs details:

- [doc] EVS, its free signing service, covers macOS and Windows only. Linux needs no signature. ([EVS](https://github.com/castlabs/electron-releases/wiki/EVS))
- [doc] castLabs advises against bundling the Widevine module, for codec-licensing and update reasons. Its build downloads the module instead. ([FAQ](https://github.com/castlabs/electron-releases/wiki/FAQ))
- [doc] Google says using Widevine products requires a licence agreement, without a fee. ([Widevine](https://developers.google.com/widevine/drm/overview)) castLabs says EVS removes the need for one to get a VMP certificate. How this applies to a personal, undistributed Linux app is [unverified].
- A castLabs maintainer said in 2021 that most large services seem to make an exception for unverified Linux clients. ([issue 5](https://github.com/castlabs/electron-releases/issues/5))
- The same maintainer reported Netflix playing on Ubuntu x64 in April 2025. A user reported Netflix and Spotify working on Ubuntu in July 2025. Others said the browser's user agent string could break playback. ([issue 199](https://github.com/castlabs/electron-releases/issues/199))
- No embedded-browser reports were found for Disney+, Prime Video, HBO Max, Apple TV+ or Crunchyroll.
- No service was found to list an embedded browser as supported.

## Where country matters

- Catalogue, plans and availability vary for all the subscription services. HBO Max's plan names also differ by region, and Disney+ help pages are regional.
- The Prime Video Linux limit read the same on the general and EU help pages. Other regions were not checked.
- Confirm that each service is offered in the viewer's country before giving it a tile.

## Suggested direction

1. Open services in full Google Chrome, not an embedded browser.
2. Use Spotify's Linux app if better audio matters, otherwise its web player.
3. Treat Prime Video as SD, and Disney+ as possibly 480p, until tested.
4. Use the normal YouTube site.

## To test on the real machine

1. Actual resolution per service in Chrome and Firefox. Netflix shows it with Ctrl+Alt+Shift+D, according to user reports.
2. Whether Disney+, HBO Max, Apple TV+ and Crunchyroll play at all.
3. Whether the processor is x86-64 or ARM, since Firefox lists Widevine for x64 Linux only.
