PORTNAME=	bloodshot
DISTVERSION=	0.1.1.20261226
PORTREVISION=	1
CATEGORIES=	graphics multimedia

MAINTAINER=	daniel@belltech.it
COMMENT=	Code-first motion graphics and film studio written in Blood
WWW=		https://github.com/anomalyco/bloodshot

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

ONLY_FOR_ARCHS=		amd64
ONLY_FOR_ARCHS_REASON=	lang/blood is only available for amd64
IGNORE_FreeBSD_14=	is untested on FreeBSD 14

BUILD_DEPENDS=	blood>=0.0.24.20261227:lang/blood \
		vulkan-headers>0:graphics/vulkan-headers
LIB_DEPENDS=	libcairo.so:graphics/cairo \
		libavcodec.so:multimedia/ffmpeg \
		libexif.so:graphics/libexif \
		libfontconfig.so:x11-fonts/fontconfig \
		libfreetype.so:print/freetype2 \
		libfribidi.so:converters/fribidi \
		libharfbuzz.so:print/harfbuzz \
		libpng.so:graphics/png \
		libwayland-client.so:graphics/wayland \
		libwgpu_native.so:graphics/wgpu-native \
		libxkbcommon.so:x11/libxkbcommon
RUN_DEPENDS=	glslc:graphics/shaderc \
		${LOCALBASE}/lib/libvulkan.so:graphics/vulkan-loader \
		noto-basic>0:x11-fonts/noto-basic

USES=		gl llvm:21,build,noexport xorg
USE_GL=		glu
USE_XORG=	xcb

USE_GITHUB=	yes
GH_ACCOUNT=	anomalyco
GH_TAGNAME=	fa47898dacede5d18572f975c8987950b59cb4ac
# The Blood commit in Bloodshot's scripts/BLOOD_SHA; it builds against that version's packages.
GH_TUPLE=	anomalyco:blood:f3fc22cb0beab5bef698feaf274a7d472deb61af:blood

PLIST_FILES=	bin/bloodshot

OPTIONS_DEFINE=		OWN_FFMPEG
OPTIONS_DEFAULT=	OWN_FFMPEG
OWN_FFMPEG_DESC=	Run a private FFmpeg with zscale, not the one in PATH

OWN_FFMPEG_RUN_DEPENDS=		${LOCALBASE}/libexec/bloodshot/ffmpeg:multimedia/bloodshot-ffmpeg
OWN_FFMPEG_RUN_DEPENDS_OFF=	ffmpeg:multimedia/ffmpeg

# graphics/wgpu-native sets no SONAME, so its package does not claim the library and pkg would refuse
# to install this one.
NO_SHLIB_REQUIRES_GLOB=	libwgpu_native.so

_BLOOD_PKGS=	abi audio color materials math motion noise timeline ui
_UNUSED_PKGS=	abi/export_tests math/tex ui/android ui/app ui/desktop ui/examples \
		ui/inbox ui/ios ui/terminal ui/web

# BLOOD_CPU=generic: programs target AVX2 unless told otherwise.
_BLOOD_ENV=	HOME=${WRKDIR}/home XDG_CACHE_HOME=${WRKDIR}/home/.cache \
		TMPDIR=${WRKDIR}/tmp \
		BLOOD_CALLS=off BLOOD_CC=${LOCALBASE}/bin/clang${LLVM_VERSION} \
		BLOOD_CPU=generic BLOOD_JOBS=${MAKE_JOBS_NUMBER} \
		BLOOD_OBJ_CACHE=0 BLOOD_TOOLCHAIN=local

# What Bloodshot's scripts/install-toolchain.sh does: copy the packages without their tests.
post-extract:
	@${MKDIR} ${WRKSRC}/pkg
.for p in ${_BLOOD_PKGS}
	@${CP} -R ${WRKSRC_blood}/pkg/${p} ${WRKSRC}/pkg/
.endfor
	@${RM} -r ${_UNUSED_PKGS:S,^,${WRKSRC}/pkg/,}
	@${FIND} ${WRKSRC}/pkg -name '*_tests.blood' -delete
	@${FIND} ${WRKSRC}/pkg -type d -name tests -prune -exec ${RM} -r {} +
	@${FIND} ${WRKSRC}/pkg -name package.blood -exec ${SED} -i '' -E \
		-e '/^[[:space:]]*(test_deps:|Batch \{ name: "tests")/d' \
		-e 's/"[^"]*_tests\.blood",?[[:space:]]*//g' \
		-e 's/,[[:space:]]*\]/]/g' \
		-e 's/,[[:space:]]*exclude:[[:space:]]*\[[[:space:]]*\]//g' {} +

post-patch:
	@${GREP} -rlE '<webgpu/' ${WRKSRC}/src/linux ${WRKSRC}/src/vendor ${WRKSRC}/pkg/ui/linux | \
		${XARGS} ${REINPLACE_CMD} -e 's,<webgpu/,<wgpu-native/,g'
	@${REINPLACE_CMD} -e 's,0\.0\.0-local,${DISTVERSION},' ${WRKSRC}/src/cli/bloodshot.blood

post-patch-OWN_FFMPEG-on:
	@${GREP} -rlE '"ff(mpeg|probe)"' ${WRKSRC}/src/host ${WRKSRC}/src/project --include '*.blood' | \
		${XARGS} ${REINPLACE_CMD} -E \
		-e 's!(command\(|args\[0\]\.clone\(\) \} else \{ )"(ffmpeg|ffprobe)"!\1"${LOCALBASE}/libexec/bloodshot/\2"!' \
		-e 's!"(ffmpeg|ffprobe)"(, "-)!"${LOCALBASE}/libexec/bloodshot/\1"\2!'

do-build:
	@${MKDIR} ${WRKDIR}/home ${WRKDIR}/tmp
	cd ${WRKSRC} && ${SETENV} ${_BLOOD_ENV} ${LOCALBASE}/bin/blood \
		--db ${WRKDIR}/db build bloodshot.cli.main -o ${WRKDIR}/bloodshot

do-install:
	${INSTALL_PROGRAM} ${WRKDIR}/bloodshot ${STAGEDIR}${PREFIX}/bin/

.include <bsd.port.mk>
