PORTNAME=	blood
DISTVERSIONPREFIX=	freebsd-
DISTVERSION=	0.0.23.20261226
CATEGORIES=	lang
MASTER_SITES=	https://github.com/bellhyve/blood/releases/download/freebsd-${_BOOTSTRAP_VERSION}/:bootstrap
DISTFILES=	${_BOOTSTRAP_NAME}.tar.xz:bootstrap
EXTRACT_ONLY=	${DISTNAME}.tar.gz

MAINTAINER=	daniel@belltech.it
COMMENT=	Systems programming language with incremental checking and testing
WWW=		https://blood-lang.org/ \
		https://github.com/bellhyve/blood

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

ONLY_FOR_ARCHS=		amd64
ONLY_FOR_ARCHS_REASON=	requires a prebuilt bootstrap compiler

USES=		llvm:21,build,run,noexport tar:xz

USE_GITHUB=	yes
GH_ACCOUNT=	bellhyve

# The compiler is written in Blood. An installed lang/blood builds it if it is
# at least as new as the bootstrap compiler; otherwise the bootstrap does.
# BLOOD_BOOTSTRAP=yes always uses the bootstrap.
_BOOTSTRAP_VERSION=	0.0.23.20261226
_BOOTSTRAP_NAME=	blood-bootstrap-${_BOOTSTRAP_VERSION}-freebsd14-${ARCH}
_BOOTSTRAP_DIR=		${WRKDIR}/${_BOOTSTRAP_NAME}

_BLOOD=		${WRKDIR}/out/blood
_BLOOD_DB=	${WRKDIR}/db
# BLOOD_CPU=generic: the compiler targets AVX2 unless told otherwise.
_BLOOD_ENV=	HOME=${WRKDIR}/home XDG_CACHE_HOME=${WRKDIR}/home/.cache \
		TMPDIR=${WRKDIR}/tmp \
		BLOOD_CALLS=off BLOOD_CC=${LOCALBASE}/bin/clang${LLVM_VERSION} \
		BLOOD_CPU=generic BLOOD_JOBS=${MAKE_JOBS_NUMBER} \
		BLOOD_OBJ_CACHE=0

PLIST_FILES=	bin/blood
PORTDATA=	*

.include <bsd.port.pre.mk>

.if ${OPSYS} == FreeBSD && ${OSVERSION} < 1405000
IGNORE=		needs inotify(2), which first appeared in FreeBSD 14.5
.endif

.if exists(${LOCALBASE}/bin/blood) && !defined(BLOOD_BOOTSTRAP)
_BLOOD_AGE!=	${PKG_BIN} version -t "$$(${PKG_BIN} query %v ${PORTNAME})" ${_BOOTSTRAP_VERSION} || true
.endif

.if defined(_BLOOD_AGE) && (${_BLOOD_AGE} == "=" || ${_BLOOD_AGE} == ">")
_BLOOD_SEED=	${LOCALBASE}/bin/blood
.else
_BLOOD_SEED=	${_BOOTSTRAP_DIR}/blood
.endif

post-extract:
	@${TAR} -xf ${_DISTDIR}/${_BOOTSTRAP_NAME}.tar.xz -C ${WRKDIR}

do-build:
	@${MKDIR} ${WRKDIR}/home ${WRKDIR}/out ${WRKDIR}/tmp
	@${ECHO_MSG} "===>  Building the compiler with ${_BLOOD_SEED}"
	cd ${WRKSRC} && ${SETENV} ${_BLOOD_ENV} BLOOD_STD_STORE=0 \
		${_BLOOD_SEED} --db ${_BLOOD_DB} build blood.drive.main -o ${_BLOOD}
# The store is sealed against this exact binary, so nothing may strip it later.
	cd ${WRKSRC} && ${SETENV} ${_BLOOD_ENV} \
		${_BLOOD} build --std-store ${WRKDIR}/out/std-store

do-install:
	${INSTALL_SCRIPT} ${_BLOOD} ${STAGEDIR}${PREFIX}/bin/blood
	@${MKDIR} ${STAGEDIR}${DATADIR}
# File times are part of the store's proof.
	${CP} -Rp ${WRKDIR}/out/std-store ${STAGEDIR}${DATADIR}/

do-test:
	@${RM} -r ${WRKDIR}/test && ${MKDIR} ${WRKDIR}/test
	cd ${WRKSRC} && ${SETENV} ${_BLOOD_ENV} \
		${STAGEDIR}${PREFIX}/bin/blood --db ${WRKDIR}/test/db test std --timeout 300

# Maintainer: install this port, set _BOOTSTRAP_VERSION to DISTVERSION, then run
# "make bootstrap-tarball" on the oldest supported FreeBSD and upload the result.
bootstrap-tarball:
	@${LOCALBASE}/bin/blood --version
	@${RM} -r ${WRKDIR}/bs && ${MKDIR} ${WRKDIR}/bs/${_BOOTSTRAP_NAME}
	${INSTALL_SCRIPT} ${LOCALBASE}/bin/blood ${WRKDIR}/bs/${_BOOTSTRAP_NAME}/
	${TAR} -cJf ${_DISTDIR}/${_BOOTSTRAP_NAME}.tar.xz --uid 0 --gid 0 \
		-C ${WRKDIR}/bs ${_BOOTSTRAP_NAME}

.include <bsd.port.post.mk>
