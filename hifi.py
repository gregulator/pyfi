import math
from typing import Dict, List, Optional
import dataclasses

class NonNumericValue(Exception):
  pass

class Expression:
  def numeric_value():
    pass

  def simplified(self):
    # Default implementation of simplified does nothing.
    return self

class LeafExpression(Expression):
  """ A LeafExpression has no child expressions. """
  def children(self):
    return []

class ConstantExpr(LeafExpression):
  def __init__(self, value):
    self._value = value

  def numeric_value(self):
    return self._value

  def str(self):
    return f"{self._value}"

class VariableExpr(LeafExpression):
  def __init__(self, varname):
    self._varname = varname 

  def numeric_value(self):
    raise NonNumericValue("Variable {self._varname} has unknown numeric value")

  def varname(self):
    return self._varname

  def str(self):
    return self._varname


class SingularExpression(Expression):
  """ A SingularExpression has one child. """
  def __init__(self, child: Expression):
    self._child = child

  def children(self):
    return [self._child]


class SqrtExpr(SingularExpression):
  def __init__(self, child: Expression):
    super().__init__(child)

  def numeric_value(self):
    return math.sqrt(self._child.numeric_value())

  def str(self):
    return f"sqrt({self._child.str()})"

  def simplified(self):
    try:
      value = self.numeric_value()
      return ConstantExpr(value)
    except NonNumericValue:
      return SqrtExpr(self._child.simplified())
    


class BinaryExpression(Expression):
  """ A BinaryExpression has two child expressions. """
  def __init__(self, a: Expression, b: Expression):
    self._a = a
    self._b = b

  def children(self):
    return [self._a, self._b]

class DivExpr(BinaryExpression):
  def __init__(self, a: Expression, b: Expression):
    super().__init__(a, b)

  def numeric_value(self):
    return self._a.numeric_value() / self._b.numeric_value()

  def str(self):
    return f"({self._a.str()} / {self._b.str()})"

  def simplified(self):
    try:
      value = self.numeric_value()
      return ConstantExpr(value)
    except NonNumericValue:
      return DivExpr(self._a.simplified(), self._b.simplified())

class PowExpr(BinaryExpression):
  def __init__(self, a: Expression, b: Expression):
    super().__init__(a, b)

  def numeric_value(self):
    return math.pow(self._a.numeric_value(), self._b.numeric_value())

  def str(self):
    return f"({self._a.str()} ^ {self._b.str()})"

  def simplified(self):
    try:
      value = self.numeric_value()
      return ConstantExpr(value)
    except NonNumericValue:
      return PowExpr(self._a.simplified(), self._b.simplified())

class MultiExpression(Expression):
  """ A MultiExpression has any number of children. """
  def __init__(self, children):
    self._children = children

  def children(self):
    return self._children


class SumExpr(MultiExpression):
  def __init__(self, children):
    super().__init__(children)

  def numeric_value(self):
    return sum(children)

  def str(self):
    return "(" + " + ".join([c.str() for c in self._children]) + ")"

  def simplified(self):
    children = []
    numeric_sum = 0
    for c in self._children:
      try:
        value = c.numeric_value()
        numeric_sum += value
      except NonNumericValue:
        children.append(c)
    if numeric_sum != 0:
      children.append(ConstantExpr(numeric_sum))
    return SumExpr(children)


class MulExpr(MultiExpression):
  def __init__(self, children: List[Expression]):
    super().__init__(children)

  def numeric_value(self):
    product = 1
    for c in self._children:
      product *= c.numeric_value()
    return product

  def str(self):
    return "(" + " * ".join([c.str() for c in self._children]) + ")"

  def simplified(self):
    children = []
    numeric_prod = 1.0
    for c in self._children:
      try:
        value = c.numeric_value()
        numeric_prod *= value
      except NonNumericValue:
        children.append(c)
    if numeric_prod != 1.0:
      children.append(ConstantExpr(numeric_prod))
    return MulExpr(children)


y = mx + b
- ((m*x) + b)   -> Add   -b
- (m*x)         -> Div   m
- x

y - b = mx + b - b
(y - b)/m = (mx + b - b)/m


class Equation():
  def __init__(self, left: Expression, right: Expression):
    self.left = left
    self.right = right

  def str(self):
    return f"{self.left.str()} = {self.right.str()}"

  def mul(self, expr):
      return Equation(MulExpr(expr, self.left), MulExpr(expr, self.right))

  def add(self, expr):
      return Equation(MulExpr(expr, self.left), MulExpr(expr, self.right))

  def simplified(self):
      return Equation(self.left.simplified(), self.right.simplified())



def replace_children(expr: Expression, children):
  """ Creates a new expressions of the same type as expr, but with the children
  replaced with children. """
  if isinstance(expr, LeafExpression):
    return expr

  if isinstance(expr, SingularExpression):
    if len(children) != 1:
      raise ValueError("Expected 1 child: {children}")
    return expr.__class__(children[0])
  elif isinstance(expr, BinaryExpression):
    if len(children) != 2:
      raise ValueError("Expected 2 children: {children}")
    return expr.__class__(children[0], children[1])
  elif isinstance(expr, MultiExpression):
    return expr.__class__(children)


def replace(expr: Expression, replacements: Dict[str, float|Expression]):
  # If expression is a variable, do the replacement.
  if type(expr) == VariableExpr:
    if expr.varname() in replacements:
      replacement = replacements[expr.varname()]
      if isinstance(replacement, float) or isinstance(replace, int):
        replacement = ConstantExpr(replacement)
      return replacement

  # Recursively replace in all child expressions.
  new_children = []
  for child in expr.children():
    new_children.append(replace(child, replacements))
  return replace_children(expr, new_children)



def _path_recursive(cur: Expression, target_var: str, path_from_root) -> List[Expression]:
  if isinstance(cur, VariableExpr):
    if cur.varname() == target_var:
      return path_from_root + [cur]
    else:
      return None

  for child in cur.children():
    path = _path_recursive(child, target_var, path_from_root + [cur])
    if path:
      return path
  return None


def path(root: Expression, target_var: str) -> Optional[List[Expression]]:
  """ Find a path from root expression to a variable named target_var,
  returning all nodes encountered along the way. If there are multiple paths,
  only a single one is returned. """
  return _path_recursive(root, target_var, [])


fs_expr = EqExpr(
  VariableExpr("fs"),
  DivExpr(
    ConstantExpr(1.0), 
    SqrtExpr(
      MulExpr([
        ConstantExpr(2*3.1415), 
        VariableExpr("cms"),
        VariableExpr("mms"),
      ])
    )
  )
)
print(fs_expr.str())

fs_2 = replace(fs_expr, {"cms": 2.0})
print(fs_2.str())

print([n.str() + "\n" for n in path(fs_expr._b, "mms")])

fs_3 = fs_2.simplified()
print(fs_3.str())
#Fs = 1/sqrt(2π*Cms*Mms)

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
class FundamentalParams:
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
