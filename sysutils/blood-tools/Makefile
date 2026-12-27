PORTNAME=	blood-tools
DISTVERSIONPREFIX=	freebsd-
DISTVERSION=	0.0.24.20261227
CATEGORIES=	sysutils textproc

MAINTAINER=	daniel@belltech.it
COMMENT=	Everyday Unix tools written in Blood
WWW=		https://blood-lang.org/ \
		https://github.com/bellhyve/blood

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

ONLY_FOR_ARCHS=		amd64
ONLY_FOR_ARCHS_REASON=	lang/blood is only available for amd64

BUILD_DEPENDS=	blood>=${DISTVERSION}:lang/blood

USES=		llvm:21,build,noexport

USE_GITHUB=	yes
GH_ACCOUNT=	bellhyve
GH_PROJECT=	blood

# program:entry point.  bmd is installed as blood-md: sysutils/bmd owns that name.
_TOOLS=		bawk:bawk2.main bbat:bbat.main bbench:bbench.main \
		bcsv:bcsv.main bdiff:bdiff.main bdu:bdu.main bfd:bfd.main \
		bfzf:bfzf.main bgrep:bgrep.main bjq:bjq.main \
		blood-loc:blood_loc.main blood-md:bmd.main \
		blood-sd:blood_sd.main blood-tools:blood_tools.main \
		bpm:bpm.main bsed:bsed.main bsort:bsort.main \
		bsqlite:bsqlitecli.main btoml:btoml.main bwc:bwc.main

# BLOOD_CPU=generic: programs target AVX2 unless told otherwise.
_BLOOD_ENV=	HOME=${WRKDIR}/home XDG_CACHE_HOME=${WRKDIR}/home/.cache \
		TMPDIR=${WRKDIR}/tmp \
		BLOOD_CALLS=off BLOOD_CC=${LOCALBASE}/bin/clang${LLVM_VERSION} \
		BLOOD_CPU=generic BLOOD_JOBS=${MAKE_JOBS_NUMBER} \
		BLOOD_OBJ_CACHE=0

PLIST_FILES=	${_TOOLS:C/:.*//:S/^/bin\//}

do-build:
	@${MKDIR} ${WRKDIR}/home ${WRKDIR}/out ${WRKDIR}/tmp
.for t in ${_TOOLS}
	cd ${WRKSRC} && ${SETENV} ${_BLOOD_ENV} ${LOCALBASE}/bin/blood \
		--db ${WRKDIR}/db build ${t:C/.*://} -o ${WRKDIR}/out/${t:C/:.*//}
.endfor

do-install:
.for t in ${_TOOLS:C/:.*//}
	${INSTALL_PROGRAM} ${WRKDIR}/out/${t} ${STAGEDIR}${PREFIX}/bin/
.endfor

.include <bsd.port.mk>
