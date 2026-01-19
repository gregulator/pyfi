import math
from typing import Dict, List, Optional, overload
import dataclasses

BL = "bl"
CMS = "cms"
EBP = "ebp"
FS = "fs"
LE = "le"
MMD = "mmd"
MMS = "mms"
N0 = "n0"
QES = "qes"
QMS = "qms"
QTS = "qts"
RE = "re"
RMS = "rms"
SD = "sd"
SPL = "spl"
VAS = "vas"
XMAX = "xmax"


@dataclasses.dataclass
class FundamentalParamsDriver:
  # TODO: Check List
  bl: Optional[float] = None
  cms: Optional[float] = None
  le: Optional[float] = None
  mmd: Optional[float] = None
  mms: Optional[float] = None
  re: Optional[float] = None
  sd: Optional[float] = None

@dataclasses.dataclass
class SmallSignalParams:
  pass


@dataclasses.dataclass
class DriverParams:
  bl: Optional[float] = None
  cms: Optional[float] = None
  ebp: Optional[float] = None
  fs: Optional[float] = None
  le: Optional[float] = None
  mmd: Optional[float] = None
  mms: Optional[float] = None
  n0: Optional[float] = None
  qes: Optional[float] = None
  qms: Optional[float] = None
  qts: Optional[float] = None
  re: Optional[float] = None
  rms: Optional[float] = None
  sd: Optional[float] = None
  spl: Optional[float] = None
  vas: Optional[float] = None
  xmax: Optional[float] = None

  def asdict(self):
    return dataclasses.asdict(self)


#d = Driver(fs=24, qts=43)
#d.specified_ts["fs"]

#Fs	Fs	Fs
#Re	Re/2	2*Re
#Qes	Qes	Qes
#Qms	Qms	Qms
#Qts	Qts	Qts
#Vas	2*Vas	2*Vas
#Sd	2*Sd	2*Sd
#Xmax	Xmax	Xmax
#Mms	2*Mms	2*Mms
#Mmd	2*Mmd	2*Mmd
#BL	BL	2*BL
#Le	Le/2	2*Le
#Cms	Cms/2	Cms/2
#Rms	2*Rms	2*Rms
#n0 (efficiency)	2*n0 (which is +3db)	2*n0 (which is +3db)
#EBP	EBP	EBP
#SPL, 1w@1m	+3dB	+3dB
#SPL, 2.83v@1m	+6dB	0dB

#Fs = 1/sqrt(2π*Cms*Mms)
#Fs = 1/sqrt(2π*(Vas/(𝜌c^2*Sd^2))*𝜌(BL)^2*Sd^2/(2π*Mms^2*Re))

def calc_fs(cms: float, mms: float) -> float:
  """ Calculates a driver's resonant frequency (Fs). """
  return 1/math.sqrt(2*math.pi*cms*mms)

def calc_ebp(fs: float, qes: float) -> float:
  """ Calculates a driver's Efficiency Bandwidth Product (EBP).

  The EBP is useful for determining a driver's suitability for various
  enclosure types.
  """
  return fs/qes

def calc_sealed_qtc(qts: float, vas: float, vc: float) -> float:
  """ Calculates the box-speaker-damping (qtc) of a driver in a sealed
  enclosure.
  """
  return qts*math.sqrt(vas/vc + 1.0)


def calc_sealed_qtc(qts: float, vas: float, vc: float) -> float:
  """ Calculates the box-speaker-damping (qtc) of a driver in a sealed
  enclosure.
  """
  return qts*math.sqrt(vas/vc + 1.0)


def calc_sealed_volume(qts: float, qtc: float, vas: float) -> float:
  """ Calculate the sealed box volume necessary to achieve desired qts.
  """
  return vas/(math.pow(qtc/qts, 2.0) -1 )

def calc_sealed_fc(vas: float, vc: float, fs: float) -> float:
  """ Calculate the resonant frequency of a sealed box.
  """
  return fs*math.sqrt(vas/vc + 1.0)

def calc_sealed_f3(qtc: float, fc: float) -> float:
  """ Calculate -3db frequency of a sealed enclosure.
  """
  return math.sqrt(((1.0/(qtc*qtc) - 2.0) + math.sqrt(1.0/(qtc*qtc) + 4.0))/2.0)*fc




# Cms=Vas/(𝜌c^2*Sd^2)
# Mms = 𝜌(BL)^2*Sd^2/(2π*n0^2*Re)

#def fs(cms=None, mms=None, vas=None, sd=None, rho=1.184, c=346.1):
#  if cms is None:
#    cms = cms(
#  return 1.0/math.sqrt(2*math.pi*cms*mms)

#def fs(cms, mms):
#  return 1.0/math.sqrt(2*math.pi*cms*mms)

#d = Driver(fs=1.0, qes=4.0, mmd=5.0).modified(fs=3)

#class Solver():
#  def __init__(self, bl=None, cms=None, ebp=None, fs=None, le=None, mmd=None, mms=None, n0=None, qes=None, qms=None, qts=None, re=None, rms=None, sd=None, spl=None, vas=None, xmax=None, rho=1.184, c=346.1):
#    self._bl = bl
#    self._cms = cms
#    self._ebp = ebp
#    self._fs = fs
#    self._le = le
#    self._mmd mmd
#    self._mms = mms
#    self._n0 = n0
#    self._qes = qes
#    self._qms = qms
#    self._qts = qts
#    self._re = re
#    self._rms = rms
#    self._sd = sd
#    self._spl = spl
#    self._vas = vas
#    self._xmax = xmax
#
#  @property
#  def fs(self):
#    if self._fs:
#      return self._fs
#      cms = Vas/(𝜌c^2*Sd^2)
#
#class Driver():
#  def __init__(self, bl=None, cms=None, ebp=None, fs=None, le=None, mmd=None, mms=None, n0=None, qes=None, qms=None, qts=None, re=None, rms=None, sd=None, spl=None, vas=None, xmax=None, rho=1.184, c=346.1):
#    self._bl = bl
#    self._cms = cms
#    self._ebp = ebp
#    self._fs = fs
#    self._le = le
#    self._mmd mmd
#    self._mms = mms
#    self._n0 = n0
#    self._qes = qes
#    self._qms = qms
#    self._qts = qts
#    self._re = re
#    self._rms = rms
#    self._sd = sd
#    self._spl = spl
#    self._vas = vas
#    self._xmax = xmax
#
#  @property
#  def fs(self):
#    if self._fs:
#      return self._fs
#      cms = Vas/(𝜌c^2*Sd^2)
#
#class _Deps():
#  "a" -> "b", "c"
