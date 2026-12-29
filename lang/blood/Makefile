PORTNAME=	blood
DISTVERSIONPREFIX=	freebsd-
DISTVERSION=	0.0.26.20261229
PORTREVISION=	1
CATEGORIES=	lang
MASTER_SITES=	https://github.com/${GH_ACCOUNT}/${PORTNAME}/releases/download/${BOOT_TAG}/:boot
DISTFILES=	${BOOT_ARCHS:@a@${BOOT_PREFIX}${a}.tar.xz:boot@}

MAINTAINER=	daniel@belltech.it
COMMENT=	Memory-safe systems language with typed effects and verification
WWW=		https://blood-lang.org/ \
		https://github.com/bellhyve/blood

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

ONLY_FOR_ARCHS=	amd64
ONLY_FOR_ARCHS_REASON=	requires a native bootstrap compiler

USE_GITHUB=	yes
GH_ACCOUNT=	bellhyve

# No telemetry, no network and no shared object cache: everything the build
# reads or writes stays under ${WRKDIR}. BLOOD_CPU=generic keeps the package
# runnable on every CPU of the architecture. Leave BLOOD_OBJ_CACHE off rather
# than pointing it at a directory: an explicit cache path makes Blood refuse
# any cache under an enclosing Git work tree, which a git ports tree is.
MAKE_ENV=	BLOOD_CALLS=off \
		BLOOD_CC=${CC} \
		BLOOD_CPU=generic \
		BLOOD_JOBS=${MAKE_JOBS_NUMBER} \
		BLOOD_OBJ_CACHE=0 \
		BLOOD_OFFLINE=1
# Compile against the standard library sources in the checkout. Only the
# staged compiler is tested against the sealed store it ships with, so
# TEST_ENV (${MAKE_ENV}) deliberately leaves BLOOD_STD_STORE unset.
BLOOD_ENV=	${MAKE_ENV} BLOOD_STD_STORE=0

PLIST_FILES=	bin/blood \
		bin/blood-dev
PORTDATA=	THIRD-PARTY-NOTICES.md UNICODE-LICENSE.txt guide migrations \
		std-store
PORTDOCS=	README.md

OPTIONS_DEFINE=	DOCS GIT LLVM

GIT_DESC=	Install Git for fetching Blood package dependencies
LLVM_DESC=	Install LLVM 23 for WebAssembly and additional code generation tools

GIT_RUN_DEPENDS=	git:devel/git
LLVM_USES=		llvm:23,run,noexport

# Pin the seed independently: a source update need not change the bootstrap ABI.
BOOT_VERSION=	0.0.26.20261229
BOOT_TAG=	freebsd-${BOOT_VERSION}
BOOT_PREFIX=	blood-bootstrap-${BOOT_VERSION}-freebsd14-
BOOT_ARCHS=	${ARCH}
BOOT_BLOOD=	${WRKDIR}/${BOOT_PREFIX}${BOOT_ARCHS}/blood

.include <bsd.port.pre.mk>

.if ${OPSYS} == FreeBSD && ${OSVERSION} < 1405000
IGNORE=		requires FreeBSD 14.5 or later for native inotify and the bootstrap ABI
.endif

# Checksum every architecture's seed, not just the one this host fetches.
.if make(makesum)
BOOT_ARCHS=	${ONLY_FOR_ARCHS}
.endif

# The store is sealed against the exact compiler image that built it, so the
# compiler is stripped first and that same file seals the store, builds
# blood-dev and gets installed.
do-build:
	@${MKDIR} ${WRKDIR}/bin ${WRKDIR}/share/blood
	cd ${WRKSRC} && ${SETENV} ${BLOOD_ENV} \
		${BOOT_BLOOD} build blood.drive.main -o ${WRKDIR}/blood-unstripped
	${INSTALL_PROGRAM} ${WRKDIR}/blood-unstripped ${WRKDIR}/bin/blood
	cd ${WRKSRC} && ${SETENV} ${BLOOD_ENV} \
		${WRKDIR}/bin/blood build --std-store ${WRKDIR}/share/blood/std-store
	cd ${WRKSRC} && ${SETENV} ${BLOOD_ENV} \
		${WRKDIR}/bin/blood build bdev.main -o ${WRKDIR}/bin/blood-dev
	${SETENV} ${BLOOD_ENV} ${WRKDIR}/bin/blood-dev gen-guide \
		--root ${WRKSRC} --out ${WRKDIR}/share/blood/guide

do-install:
# Install the sealing image verbatim; stripping it again would void the seal.
	${INSTALL} ${COPY} -m ${BINMODE} ${WRKDIR}/bin/blood ${STAGEDIR}${PREFIX}/bin
	${INSTALL_PROGRAM} ${WRKDIR}/bin/blood-dev ${STAGEDIR}${PREFIX}/bin
	@${MKDIR} ${STAGEDIR}${DATADIR}
	${INSTALL_DATA} ${WRKSRC}/THIRD-PARTY-NOTICES.md ${WRKSRC}/UNICODE-LICENSE.txt \
		${STAGEDIR}${DATADIR}
	cd ${WRKDIR}/share/blood && ${COPYTREE_SHARE} guide ${STAGEDIR}${DATADIR}
# Preserve sealed file modes and proof timestamps.
	${CP} -Rp ${WRKDIR}/share/blood/std-store ${STAGEDIR}${DATADIR}
	cd ${WRKSRC}/releases && ${COPYTREE_SHARE} migrations ${STAGEDIR}${DATADIR}

do-install-DOCS-on:
	@${MKDIR} ${STAGEDIR}${DOCSDIR}
	${INSTALL_DATA} ${WRKSRC}/README.md ${STAGEDIR}${DOCSDIR}

# Run the staged compiler the way an installed one runs: outside the checkout
# and without BLOOD_STD_STORE, so it has to find and accept its own store.
do-test:
	${STAGEDIR}${PREFIX}/bin/blood --version
	${STAGEDIR}${PREFIX}/bin/blood-dev --version
	${SH} ${WRKSRC}/tools/check-packaged-std.sh ${STAGEDIR}${PREFIX}/bin/blood
	@${MKDIR} ${WRKDIR}/smoke
	${CP} ${WRKSRC}/skills/blood/examples/hello.blood ${WRKDIR}/smoke
	cd ${WRKDIR}/smoke && ${SETENV} ${TEST_ENV} \
		${STAGEDIR}${PREFIX}/bin/blood run hello.blood
	cd ${WRKDIR}/smoke && ${SETENV} ${TEST_ENV} \
		${STAGEDIR}${PREFIX}/bin/blood guide language > /dev/null

# Maintainer: run after "make build" on the oldest supported FreeBSD, and upload the result.
bootstrap-tarball:
	@${RM} -r ${WRKDIR}/boot && ${MKDIR} ${WRKDIR}/boot/${BOOT_PREFIX}${ARCH}
	${CP} -p ${WRKDIR}/bin/blood ${WRKDIR}/boot/${BOOT_PREFIX}${ARCH}/
	${TAR} -cJf ${_DISTDIR}/${BOOT_PREFIX}${ARCH}.tar.xz --uid 0 --gid 0 \
		-C ${WRKDIR}/boot ${BOOT_PREFIX}${ARCH}

.include <bsd.port.post.mk>
