# SPDX-License-Identifier: Apache-2.0
ROWS="""
natural number|number class|characteristic=nonnegative or positive whole number by convention|target=counting and discrete quantities
integer|number class|characteristic=whole number including additive inverse and zero|target=arithmetic without fractional part
transcendental number|number class|characteristic=not root of nonzero rational coefficient polynomial|target=numbers outside algebraic classes
algebraic number|number class|characteristic=root of nonzero rational coefficient polynomial|target=polynomially definable numbers
perfect number|integer classification|characteristic=sum of proper positive divisors equals itself|target=divisor additive structure
composite number|integer classification|characteristic=positive integer greater than one with proper factor|target=nonprime positive integers above one
greatest common divisor|integer arithmetic quantity|characteristic=largest positive common divisor|target=shared divisibility of integers
least common multiple|integer arithmetic quantity|characteristic=smallest positive common multiple|target=shared integer multiples
Bezout identity|number theory theorem|characteristic=gcd is integer linear combination|target=pair of integer arguments
Chinese remainder theorem|number theory theorem|characteristic=pairwise coprime moduli yield unique residue solution|target=simultaneous modular congruences
Fermat little theorem|number theory theorem|characteristic=prime modulus implies exponent congruence relation|target=powers of integers modulo prime
Euler totient function|number theory function|characteristic=counts positive residues coprime to modulus|target=units in modular arithmetic
Euler theorem modular arithmetic|number theory theorem|characteristic=coprime base to totient power congruent one|target=modular exponentiation for general modulus
Diophantine equation|equation class|characteristic=solutions restricted to integer values|target=integer constrained equation solvability
Pell equation|Diophantine equation type|characteristic=squared variable minus nonsquare coefficient times square equals one|target=integer solutions of quadratic form
Pythagorean triple|integer geometry concept|characteristic=positive integers satisfying right triangle square relation|target=integral right triangle side lengths
fundamental group|algebraic topology structure|component=based loop homotopy classes|function=encodes topological loop structure
homeomorphism|topological map|characteristic=continuous bijection with continuous inverse|target=topological equivalence of spaces
homotopy|topological relationship|characteristic=continuous deformation between maps|target=equivalence through continuous deformation
path connected space|topological space property|characteristic=every point pair joined by continuous path|target=path based connectivity
simply connected space|topological space property|characteristic=path connected with contractible loops|target=absence of nontrivial fundamental loop classes
open set|topological concept|characteristic=member of specified topology|target=neighborhood structure of space
closed set|topological concept|characteristic=complement is an open set|target=closed subsets of space
closure of set|topological construction|characteristic=smallest closed set containing given subset|target=adjoining all necessary limit points
interior of set|topological construction|characteristic=largest open set contained in subset|target=points with contained neighborhoods
boundary of set|topological construction|characteristic=intersection of closures of set and complement|target=interface of subset and exterior
dense subset|topological property|characteristic=closure equals entire ambient space|target=approximation throughout space
discrete topology|topological structure|characteristic=every subset is open|target=maximal topology on underlying set
product topology|topological structure|characteristic=coarsest topology making coordinate projections continuous|target=Cartesian product topological structure
quotient topology|topological structure|characteristic=subsets open when preimages under quotient open|target=topology of identified point classes
supremum|order theory concept|characteristic=least upper bound when it exists|target=upper bounding elements of subset
infimum|order theory concept|characteristic=greatest lower bound when it exists|target=lower bounding elements of subset
monotone sequence theorem|analysis theorem|characteristic=bounded monotone real sequence converges|target=ordered sequences of real numbers
Cauchy sequence|analysis sequence concept|characteristic=terms eventually mutually arbitrarily close|target=intrinsic convergence criterion
epsilon delta continuity|analysis function property|characteristic=output distance controlled by sufficiently small input distance|target=local continuity at point
Lipschitz continuity|analysis function property|characteristic=output change bounded by constant times input distance|target=strong uniform regularity condition
uniform boundedness|analysis family property|characteristic=one finite bound holds across family and domain|target=simultaneous boundedness of functions
pointwise convergence|analysis function sequence property|characteristic=convergence separately at every fixed input|target=individual point limiting values
dominated convergence theorem|integration theorem|characteristic=integrable domination permits limit under integral|target=limit interchange for measurable functions
monotone convergence theorem|integration theorem|characteristic=increasing nonnegative measurable sequence integrals converge to limit integral|target=monotonic limit interchange
Fatou lemma|integration theorem|characteristic=integral of liminf bounded above by liminf integrals|target=nonnegative measurable function sequences
Fubini theorem|integration theorem|characteristic=integrability permits equivalent iterated integral orders|target=integration over product measure spaces
Tonelli theorem|integration theorem|characteristic=nonnegative measurable functions admit iterated integrals|target=possibly infinite product space integrals
Lebesgue measure|measure theory object|characteristic=translation invariant extension of Euclidean length volume|target=measurable Euclidean subsets
sigma algebra|measure theory object|characteristic=closed under complement and countable unions|target=collection of measurable events
measure zero set|measure theory concept|characteristic=assigned zero total measure|target=negligible subsets relative to measure
almost everywhere|measure theory qualifier|characteristic=property fails only on null set|target=measure based exceptional sets
Jacobian determinant|multivariable analysis quantity|function=scales infinitesimal oriented volume under differentiable maps|target=local coordinate transformation
implicit function theorem|analysis theorem|characteristic=invertible partial derivative permits local solving|target=variables defined by implicit equations
inverse function theorem|analysis theorem|characteristic=invertible derivative implies local differentiable inverse|target=locally nonsingular smooth maps
chain rule|calculus differentiation rule|function=computes derivative of composition|component=outer derivative and inner derivative
product rule|calculus differentiation rule|component=each factor derivative times other factor|target=derivative of product
integration by parts|calculus integration method|characteristic=reverses product differentiation identity|target=integrals of product expressions
integration by substitution|calculus integration method|characteristic=changes integration variable with derivative factor|target=reverse chain rule integration
Green theorem|vector calculus theorem|characteristic=relates planar closed boundary integral to area integral|target=two dimensional circulation
Stokes theorem|vector calculus theorem|characteristic=circulation around boundary equals surface curl integral|target=oriented surface and boundary
divergence theorem|vector calculus theorem|characteristic=boundary flux equals interior divergence integral|target=closed surface and volume
Laplace operator|differential operator|characteristic=divergence of gradient in Euclidean setting|target=local second order spatial variation
harmonic function|partial differential equation solution|characteristic=Laplace operator equals zero|target=solutions of Laplace equation
ordinary differential equation|equation class|characteristic=derivatives with respect to one independent variable|target=unknown functions of one variable
partial differential equation|equation class|characteristic=partial derivatives of multivariable functions|target=unknown functions depending on several variables
homogeneous linear differential equation|differential equation type|characteristic=linear operator applied to unknown equals zero|target=linear solution superposition
Wronskian|differential equation quantity|component=determinant of functions and successive derivatives|target=linear independence test under suitable assumptions
integrating factor|differential equation method|function=multiplies equation to obtain exact derivative|target=selected first order differential equations
initial value problem|differential equation problem|component=equation and prescribed starting values|target=solution satisfying initial conditions
boundary value problem|differential equation problem|component=equation and prescribed boundary constraints|target=solution meeting separated endpoint conditions
Fourier series|functional representation|characteristic=periodic function represented by trigonometric basis|target=frequency components on bounded period
Fourier transform|integral transform|function=converts spatial or temporal representation to frequency|target=frequency domain analysis
Laplace transform|integral transform|characteristic=exponential weighting of function over time|target=algebraic transformed differential equations
convolution|mathematical operation|characteristic=integrates product with shifted reversed argument|target=combination under translation structure
orthonormal basis|linear algebra basis type|characteristic=unit mutually orthogonal spanning vectors|target=coordinate representation preserving inner product
projection matrix|matrix category|characteristic=idempotent linear transformation matrix|target=projection onto image along kernel
nilpotent matrix|matrix category|characteristic=some positive power equals zero matrix|target=algebraic behavior under repeated multiplication
idempotent matrix|matrix category|characteristic=square equals original matrix|target=unchanged action after first application
Hermitian matrix|matrix category|characteristic=equals its conjugate transpose|target=complex analogue of real symmetric matrices
unitary matrix|matrix category|characteristic=conjugate transpose equals inverse|target=complex inner product preserving maps
normal matrix|matrix category|characteristic=commutes with its conjugate transpose|target=unitary diagonalizability condition
orthogonal projection|linear transformation|characteristic=residual vector perpendicular to target subspace|target=nearest subspace approximation
quadratic form|algebraic expression|characteristic=homogeneous polynomial of total degree two|target=second degree geometry and optimization
characteristic polynomial|linear algebra polynomial|characteristic=determinant of scalar identity minus matrix|target=algebraic eigenvalue determination
minimal polynomial|linear algebra polynomial|characteristic=monic least degree polynomial annihilating operator|target=algebraic structure of linear operator
Cayley Hamilton theorem|linear algebra theorem|characteristic=matrix satisfies own characteristic polynomial|target=polynomial identities of square matrices
Jordan normal form|matrix representation|component=Jordan blocks of eigenvalue and superdiagonal ones|target=similarity classification over algebraically closed field
"""
