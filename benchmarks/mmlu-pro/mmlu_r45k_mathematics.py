# SPDX-License-Identifier: Apache-2.0
ROWS = """
bijection|set function property|characteristic=both injective and surjective mapping|effect=one to one correspondence between sets
injection|set function property|characteristic=distinct inputs have distinct outputs|function=embeds domain without collisions
surjection|set function property|characteristic=each codomain element has preimage|target=entire declared function codomain
inverse function|set function concept|characteristic=reverses original bijective function|effect=composition gives corresponding identity functions
identity function|set function concept|characteristic=every element maps to itself|function=leaves arguments unchanged
equivalence relation|relation property|component=reflexivity symmetry and transitivity|effect=partitions set into equivalence classes
partial order|relation property|component=reflexivity antisymmetry and transitivity|effect=orders elements without universal comparability
total order|relation property|characteristic=every pair of elements comparable|component=partial order with comparability
Cartesian product|set construction|component=ordered pairs from two sets|function=constructs combined element space
power set|set construction|component=all subsets of given set|characteristic=contains empty set and original set
set complement|set operation|characteristic=elements of universe outside specified set|target=relative universal set and subset
symmetric difference|set operation|characteristic=elements in exactly one operand|component=union excluding the intersection
union of sets|set operation|characteristic=elements contained in at least one operand|function=combines memberships without duplication
intersection of sets|set operation|characteristic=elements shared by every operand|function=restricts to common membership
countable set|set cardinality concept|characteristic=finite or enumerable by natural numbers|target=set capable of countable listing
uncountable set|set cardinality concept|characteristic=cannot be listed exhaustively by natural numbers|target=sets exceeding countable cardinality
well ordering principle|number theory principle|characteristic=every nonempty natural number subset has least element|target=ordered natural number domain
mathematical induction|proof technique|component=base case and inductive implication|function=proves indexed claims for natural numbers
proof by contradiction|proof technique|characteristic=assumes negation and derives impossibility|function=establishes proposition through inconsistency
constructive proof|proof technique|characteristic=provides explicit witness or construction|function=establishes existence by exhibited object
contrapositive|logical equivalence|characteristic=negates and reverses implication terms|effect=preserves logical equivalence to implication
rational number|number class|characteristic=ratio of integers with nonzero denominator|target=field of rational quantities
irrational number|number class|characteristic=real number not expressible as integer quotient|target=nonrational real number subset
complex number|number class|component=real part and imaginary part|characteristic=expressible as real plus imaginary multiple
complex conjugate|number operation|characteristic=reverses sign of imaginary component|target=complex number with fixed real part
prime number|integer class|characteristic=positive integer greater than one with two divisors|target=integers divisible only by one and self
Euclidean algorithm|number theoretic method|characteristic=repeated division with remainder decreases divisor|function=computes greatest common divisor
modular arithmetic|number system|characteristic=integers identified by remainder congruence|target=arithmetic modulo fixed positive integer
fundamental theorem of arithmetic|number theoretical theorem|characteristic=integers above one uniquely factor into primes up to order|target=positive integer prime factorization
group|algebraic structure|component=associative operation identity and inverses|target=set closed under binary operation
abelian group|algebraic structure|characteristic=group operation is commutative|component=group structure with commutativity
ring|algebraic structure|component=abelian addition and associative multiplication with distributivity|target=set with compatible binary operations
field|algebraic structure|characteristic=nonzero elements have multiplicative inverses|component=commutative ring with unity and inverses
vector space|linear algebra structure|component=vector addition and scalar multiplication|characteristic=satisfies vector space axioms over field
subspace|linear algebra structure|characteristic=closed under vector addition and scalar multiplication|target=subset of ambient vector space
basis|linear algebra concept|component=linearly independent spanning vectors|function=uniquely represents vectors through coordinates
dimension|linear algebra quantity|component=cardinality of any vector space basis|function=measures independent coordinate degrees
linear independence|linear algebra property|characteristic=zero combination requires all coefficients zero|target=set of vectors
span|linear algebra construction|component=all finite linear combinations of specified vectors|target=vector subset generating subspace
rank|linear algebra quantity|component=dimension of linear transformation image|function=measures independent output directions
nullity|linear algebra quantity|component=dimension of linear map kernel|function=measures independent directions mapped to zero
rank nullity theorem|linear algebra theorem|characteristic=rank plus nullity equals finite domain dimension|target=linear map between vector spaces
eigenvector|linear algebra object|characteristic=nonzero vector mapped to scalar multiple itself|target=linear operator or square matrix
eigenvalue|linear algebra quantity|characteristic=scalar multiplier associated with eigenvector|target=linear operator invariant vector direction
diagonalizable matrix|linear algebra matrix property|characteristic=similar to a diagonal matrix|effect=has basis of independent eigenvectors
determinant|linear algebra scalar|characteristic=alternating multilinear volume scale factor for square matrix|function=detects invertibility through nonzero value
matrix trace|linear algebra scalar|component=sum of main diagonal entries|characteristic=invariant under matrix similarity
orthogonal matrix|linear algebra matrix type|characteristic=transpose equals inverse for real square matrix|effect=preserves Euclidean inner products
symmetric matrix|linear algebra matrix type|characteristic=matrix equals its transpose|target=real square matrix entries
positive definite matrix|linear algebra matrix property|characteristic=quadratic form strictly positive for nonzero vectors|target=real symmetric square matrices
inner product|linear algebra structure|characteristic=positive definite conjugate symmetric sesquilinear form|function=defines lengths and angles
orthogonal complement|linear algebra construction|characteristic=vectors orthogonal to every vector in subspace|target=given subspace in inner product space
Cauchy Schwarz inequality|mathematical inequality|characteristic=absolute inner product bounded by product of norms|target=inner product space vectors
limit|analysis concept|characteristic=function values approach fixed value near point|target=specified approach in domain
continuity|analysis function property|characteristic=limit equals function value at point|target=function behavior near domain point
uniform continuity|analysis function property|characteristic=single input tolerance works across domain|target=global control of function variation
differentiability|analysis function property|characteristic=difference quotient has finite limit at point|effect=implies continuity at point
derivative|calculus quantity|characteristic=limit of local difference quotient|function=measures instantaneous rate of change
partial derivative|multivariable calculus quantity|characteristic=varies one variable holding others fixed|function=measures coordinate directional change
gradient|multivariable calculus vector|component=vector of first partial derivatives|function=points toward steepest local increase in Euclidean coordinates
divergence|vector calculus scalar|component=sum of matching vector component partial derivatives|function=measures local net outward flux density
curl|vector calculus vector|characteristic=antisymmetric combinations of spatial partial derivatives|function=measures local circulation density in three dimensions
Jacobian matrix|multivariable calculus matrix|component=first partial derivatives of vector function|function=represents derivative linearization
Hessian matrix|multivariable calculus matrix|component=second partial derivatives of scalar function|function=represents local quadratic curvature
fundamental theorem of calculus|analysis theorem|characteristic=relates differentiation with definite integration|function=computes integrals using antiderivatives under conditions
mean value theorem|analysis theorem|characteristic=some interior derivative equals secant slope|target=continuous differentiable function on interval
Taylor series|analysis series representation|component=derivatives at center divided by factorials|characteristic=power series expansion when convergence conditions hold
absolute convergence|analysis series property|characteristic=series of absolute term values converges|effect=implies ordinary convergence
conditional convergence|analysis series property|characteristic=ordinary series converges but absolute series diverges|target=real or complex infinite series
uniform convergence|analysis function sequence property|characteristic=approximation error uniformly small across domain|target=sequence of functions
metric space|mathematical space|component=set and nonnegative symmetric distance satisfying triangle inequality|function=defines abstract distance and convergence
complete metric space|metric property|characteristic=every Cauchy sequence converges within space|target=metric space points
compactness|topological property|characteristic=every open cover has finite subcover|target=topological space or subset
Hausdorff space|topological property|characteristic=distinct points possess disjoint open neighborhoods|target=topological space separation
Bernoulli distribution|probability distribution|characteristic=two outcomes with success probability|target=single binary random trial
binomial distribution|probability distribution|characteristic=counts successes in fixed independent Bernoulli trials|target=number of successful outcomes
Poisson distribution|probability distribution|characteristic=nonnegative integer counts with fixed mean rate parameter|target=discrete event count model
normal distribution|probability distribution|characteristic=symmetric bell shaped density with location and scale|target=continuous real random variable
exponential distribution|probability distribution|characteristic=nonnegative continuous memoryless waiting time|target=interarrival time model
"""
