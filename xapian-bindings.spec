# Interpreter modules (Python, Java JNI, Tcl) reference symbols provided
# by the host runtime. Upstream does not pass -no-undefined for them.
%global _disable_ld_no_undefined 1

Summary:	Bindings for the Xapian
Name:		xapian-bindings
Version:	2.2.1
Release:	1
License:	GPLv2+
Group:		Development/Other
URL:		https://www.xapian.org/
Source0:	https://oligarchy.co.uk/xapian/%{version}/%{name}-%{version}.tar.xz
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	slibtool
BuildRequires:	make
BuildRequires:	pkgconfig(xapian-core) >= %{version}
BuildRequires:	pkgconfig(python)
BuildRequires:	python%{pyver}dist(sphinx)
BuildRequires:	pkgconfig(tcl)
BuildRequires:	pkgconfig(ruby)
BuildRequires:	java-current-devel
BuildRequires:	javapackages-filesystem

%description
SWIG and JNI bindings allowing Xapian to be used from various
other programming languages.

%package java
Summary:	Files needed for developing Java applications which use Xapian
Group:		Development/Java
Requires:	xapian-core >= %{version}
Requires:	java-current
Requires:	javapackages-filesystem

%description java
This package provides the files needed for developing Java applications which
use Xapian.

%package python
Summary:	Files needed for developing Python scripts which use Xapian
Group:		Development/Python
Requires:	xapian-core >= %{version}

%description python
This package provides the files needed for developing
Python scripts which use Xapian.

%package ruby
Summary:	Files needed for developing Ruby applications which use Xapian
Group:		Development/Ruby
Requires:	xapian-core >= %{version}
Requires:	ruby

%description ruby
This package provides the files needed for developing
Ruby applications which use Xapian.

%package tcl
Summary:	Files needed for developing TCL scripts which use Xapian
Group:		Development/Other
Requires:	xapian-core >= %{version}
Requires:	tcl

%description tcl
This package provides the files needed for developing
TCL scripts which use Xapian.

%prep
%autosetup -p1

%build
# Upstream installs the Python bytecode it generates here. An inherited
# PYTHONDONTWRITEBYTECODE=1 makes those rules pass without writing the files.
unset PYTHONDONTWRITEBYTECODE
# Point at the current JDK. The java_home rpm macro is not the java-current symlink.
export JAVA_HOME=/usr/lib/jvm/java
export JDK_HOME=/usr/lib/jvm/java
export PATH="/usr/lib/jvm/java/bin:${PATH}"
export TCL_LIB=%{tcl_sitearch}
export TCL_INC=%{_includedir}
export PYTHON3=%{__python}
export PYTHON3_LIB=%{python_sitearch}

%configure \
	--with-python3 \
	PYTHON3=%{__python} \
	PYTHON3_LIB=%{python_sitearch} \
	--with-ruby \
	--with-tcl \
	--with-java

# slibtoolize replaces ltmain.sh, so the generated ./libtool script does not link.
%make_build LIBTOOL=slibtool-shared

%install
unset PYTHONDONTWRITEBYTECODE
%make_install LIBTOOL=slibtool-shared

# jnidir is $(abs_builddir)/built, so the module lands under the buildroot
# copy of that absolute path rather than %{_libdir}.
jni_so=$(find "%{buildroot}" -name libxapian_jni.so -print -quit)
test -n "$jni_so"
install -D -m755 "$jni_so" "%{buildroot}%{_libdir}/libxapian_jni.so"
rm -f "$jni_so"
# rpm eats one layer of percents, so %%%% is the shell %% operator.
top=$(pwd)
top=${top#/}
top=${top%%%%/*}
rm -rf "%{buildroot}/$top"

install -d -m755 %{buildroot}%{_jnidir}
install -m644 java/built/xapian.jar %{buildroot}%{_jnidir}/xapian.jar

# automake copies the bytecode next to __init__.py. Python loads it from __pycache__.
pycdir="%{buildroot}%{python_sitearch}/xapian/__pycache__"
mkdir -p "$pycdir"
find "%{buildroot}%{python_sitearch}/xapian" -maxdepth 1 -name '__init__.cpython-*.pyc' -exec mv {} "$pycdir/" \;
rm -f "%{buildroot}%{_docdir}/%{name}/python3/html/.buildinfo"

%files java
%doc %{_docdir}/%{name}/java
%{_libdir}/libxapian_jni.so
%{_jnidir}/xapian.jar

%files python
%doc %{_docdir}/%{name}/python3
%{python_sitearch}/xapian/

%files ruby
%doc %{_docdir}/%{name}/ruby
%{ruby_sitearchdir}/_xapian.so
%{ruby_sitelibdir}/xapian.rb

%files tcl
%doc %{_docdir}/%{name}/tcl8
%{tcl_sitearch}/xapian%{version}/
