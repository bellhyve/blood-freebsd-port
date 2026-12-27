PORTNAME=	ffmpeg
DISTVERSION=	9.0.2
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
		nasm:devel/nasm
LIB_DEPENDS=	libSvtAv1Enc.so:multimedia/svt-av1 \
		libdav1d.so:multimedia/dav1d \
		libdrm.so:graphics/libdrm \
		libopus.so:audio/opus \
		libva.so:multimedia/libva \
		libvpx.so:multimedia/libvpx \
		libx264.so:multimedia/libx264 \
		libx265.so:multimedia/x265 \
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

PLIST_FILES=	libexec/bloodshot/ffmpeg \
		libexec/bloodshot/ffprobe

do-install:
	@${MKDIR} ${STAGEDIR}${PREFIX}/libexec/bloodshot
.for p in ffmpeg ffprobe
	${INSTALL_PROGRAM} ${WRKSRC}/${p} ${STAGEDIR}${PREFIX}/libexec/bloodshot/
.endfor

.include <bsd.port.mk>
