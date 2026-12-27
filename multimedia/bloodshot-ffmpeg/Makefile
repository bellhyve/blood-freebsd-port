PORTNAME=	ffmpeg
DISTVERSION=	9.0.2
PORTREVISION=	1
CATEGORIES=	multimedia
MASTER_SITES=	https://ffmpeg.org/releases/
PKGNAMEPREFIX=	bloodshot-

MAINTAINER=	daniel@belltech.it
COMMENT=	Private FFmpeg with the zscale filter for graphics/bloodshot
WWW=		https://ffmpeg.org/

LICENSE=	GPLv2+
LICENSE_FILE=	${WRKSRC}/COPYING.GPLv2

ONLY_FOR_ARCHS=		amd64
ONLY_FOR_ARCHS_REASON=	graphics/bloodshot is only available for amd64

BUILD_DEPENDS=	ffnvcodec-headers>=11.1.5.2:multimedia/ffnvcodec-headers \
		libx264>0:multimedia/libx264 \
		nasm:devel/nasm \
		x265>0:multimedia/x265
LIB_DEPENDS=	libSvtAv1Enc.so:multimedia/svt-av1 \
		libdav1d.so:multimedia/dav1d \
		libdrm.so:graphics/libdrm \
		libopus.so:audio/opus \
		libva.so:multimedia/libva \
		libvpx.so:multimedia/libvpx \
		libzimg.so:graphics/sekrit-twc-zimg

USES=		compiler:c17 gmake localbase:ldflags pkgconfig tar:xz

# FreeBSD's multimedia/ffmpeg leaves zscale out by default (ZIMG option). This one installs outside
# PATH so it never replaces it. Drop this port once that option is on by default.
HAS_CONFIGURE=	yes
CONFIGURE_LOG=	ffbuild/config.log
CONFIGURE_ARGS=	--prefix="${PREFIX}/libexec/bloodshot" \
		--bindir="${PREFIX}/libexec/bloodshot" \
		--cc="${CC}" \
		--cxx="${CXX}" \
		--disable-autodetect \
		--disable-debug \
		--disable-doc \
		--disable-ffplay \
		--enable-bzlib \
		--enable-cuvid \
		--enable-ffnvcodec \
		--enable-gpl \
		--enable-libdav1d \
		--enable-libdrm \
		--enable-libopus \
		--enable-libsvtav1 \
		--enable-libvpx \
		--enable-libx264 \
		--enable-libx265 \
		--enable-libzimg \
		--enable-lzma \
		--enable-nvdec \
		--enable-nvenc \
		--enable-pthreads \
		--enable-vaapi \
		--enable-zlib
ALL_TARGET=	ffmpeg ffprobe

# x264 and x265 change library number with every release, so FreeBSD's quarterly and latest packages
# differ. Private copies let this package work with both.
_OWN_LIBS=	x264 x265
CONFIGURE_ARGS+=	--extra-ldflags="-Wl,-rpath,${PREFIX}/libexec/bloodshot"
NO_SHLIB_REQUIRES_GLOB=	libx264.so.* libx265.so.*
NO_SHLIB_PROVIDES_GLOB=	libx264.so.* libx265.so.*

PLIST_FILES=	libexec/bloodshot/ffmpeg \
		libexec/bloodshot/ffprobe

do-install:
	@${MKDIR} ${STAGEDIR}${PREFIX}/libexec/bloodshot
.for p in ffmpeg ffprobe
	${INSTALL_PROGRAM} ${WRKSRC}/${p} ${STAGEDIR}${PREFIX}/libexec/bloodshot/
.endfor
.for l in ${_OWN_LIBS}
	${INSTALL_LIB} ${LOCALBASE}/lib/lib${l}.so.[0-9]* ${STAGEDIR}${PREFIX}/libexec/bloodshot/
	@cd ${STAGEDIR}${PREFIX} && ${LS} libexec/bloodshot/lib${l}.so.* >> ${TMPPLIST}
.endfor

.include <bsd.port.mk>
