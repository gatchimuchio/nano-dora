# SPDX-License-Identifier: Apache-2.0
"""Signals, sampling, modulation, and communication-system architecture."""
from mmlu_r30s_common import make_graph
G=make_graph("signals_communication_r31","""
continuous time signal^^signal class^defined for every real time instant|continuous independent time;amplitude may vary across time|function x of continuous t^characteristic=continuous time domain
discrete time signal^^signal class^defined at discrete index positions|indexed sequence of values;sample instants separated in time|integer time index^characteristic=discrete time domain
analog signal^^signal class^continuous range of amplitudes|continuously variable amplitude;physical quantity represents information|analog representation^characteristic=continuous amplitude values
digital signal^^signal class^finite set of symbol values|quantized discrete amplitudes;information represented by discrete symbols|bit or symbol representation^characteristic=discrete amplitude values
periodic signal^^signal class^repeats exactly|repeating waveform;fixed nonzero time period|shift by period leaves signal unchanged^characteristic=time translation repetition
aperiodic signal^^signal class^waveform does not repeat exactly|nonrepeating time pattern;lacks finite repetition period|no finite fundamental period^opposite=periodic signal
even signal^^signal symmetry^symmetric about time origin|mirror symmetry around t equals zero;time reversal leaves amplitude unchanged|x of negative t equals x of t^characteristic=even time symmetry
odd signal^^signal symmetry^antisymmetric about time origin|opposite sign across time origin;time reversal changes sign|x of negative t equals negative x of t^characteristic=odd time symmetry
unit step signal^^basic signal^zero before origin|zero for negative time;unit level after origin|one for positive time^characteristic=instantaneous switch from zero to one
unit impulse signal^^basic signal^localized distribution at time origin|dirac impulse;unit integral over time|unit area concentrated at origin^characteristic=unit area
causal system^^system class^response never precedes excitation|output depends on present or past input;future samples not required|no dependence on future input^characteristic=causal dependence
time invariant system^^system class^delay input by fixed time|input time shift;output shifts by identical time without shape change|same input output behavior at different times^characteristic=time shift commutation
linear time invariant system^lti system^system class^obeys superposition|linear mapping;time shift invariant response|shift commutation^characteristic=linearity and time invariance
impulse response^^system representation^output to unit impulse|response excited by dirac delta;determines convolution output for lti system|fully characterizes lti operator^function=characterize linear time invariant system
step response^^system representation^output to unit step input|response to sudden constant input;integral of impulse response for causal lti system|step excitation response^function=characterize transient behavior
convolution^^signal operation^integral or sum of product with shifted reversed signal|sliding reversed kernel product;accumulates over shift index|combines input with impulse response^function=compute linear time invariant system output
cross correlation^^signal operation^compares two shifted signals|similarity versus relative delay;product without convolution reversal convention|detects relative lag^function=estimate similarity across lag
autocorrelation^^signal operation^correlation of signal with shifted self|self correlation at lags;describes repeated structure or dependence|reveals correlation across time separation^function=measure lagged self similarity
fourier series^^signal representation^periodic signal represented by sinusoids|decomposition of periodic waveform;discrete harmonic frequencies|integer multiples of fundamental frequency^component=harmonic components
fourier transform^^signal representation^decomposition into frequency spectrum|maps time to frequency;applies complex exponential kernel|integrates signal times exponential^product=frequency spectrum
discrete fourier transform^dft^signal representation^finite sampled sequence input|finite length discrete time samples;finite discrete frequency coefficients|indexed spectral components^product=discrete spectrum
fast fourier transform^fft^signal algorithm^efficient computation of discrete transform|accelerated dft computation;decomposes transform into smaller operations|divide and conquer frequency transform^function=efficient discrete fourier transform
spectral leakage^^spectral phenomenon^finite time observation|truncated signal record;energy spreads between spectral bins|noninteger observed frequency cycles^cause=finite window
window function^^signal processing operation^weights finite signal segment|tapers observation samples;controls spectral sidelobe tradeoff|shapes frequency response of analysis window^function=control spectral leakage
sampling theorem^^signal principle^bandlimited continuous signal|finite highest signal frequency;sampling rate exceeds twice highest frequency|reconstructible without aliasing^characteristic=minimum sampling rate twice bandwidth
aliasing^^sampling phenomenon^sampling slower than required by signal bandwidth|insufficient sampling rate;distinct frequencies yield same samples|high frequencies fold into lower frequencies^cause=undersampling
anti aliasing filter^^signal processing device^low-pass before sampling|prefilters analog signal;removes frequencies above usable sampling bandwidth|prevents spectral folding^function=prevent aliasing
quantization noise^^conversion phenomenon^rounding continuous amplitude to levels|discretization of amplitude;difference between sample and selected level|quantization error^cause=finite amplitude resolution
sample and hold^^conversion circuit^captures instantaneous input voltage|samples analog input;holds captured value during conversion|maintains voltage temporarily^function=hold sampled amplitude
pulse code modulation^pcm^digital representation^samples and quantizes analog waveform|discrete samples with finite levels;encodes levels as binary words|binary representation of sampled amplitudes^function=represent sampled analog signal digitally
delta modulation^^digital representation^encodes sign of successive approximation error|one-bit up down steps;tracks signal by staircase estimate|differential staircase representation^characteristic=one bit per approximation step
amplitude modulation^^modulation method^carrier amplitude varied by message|message changes carrier envelope;carrier frequency nominally fixed|information encoded in amplitude^characteristic=variable carrier amplitude
frequency modulation^^modulation method^carrier instantaneous frequency varied|message changes instantaneous frequency;carrier amplitude nominally constant|information encoded through frequency deviation^characteristic=variable carrier frequency
phase modulation^^modulation method^carrier phase varies with message|message changes carrier angle;amplitude nominally constant|information encoded through phase deviation^characteristic=variable carrier phase
amplitude shift keying^ask modulation^digital modulation^discrete carrier amplitude levels|symbols select amplitude;frequency and phase held fixed in model|carrier amplitude keyed by bits^characteristic=discrete amplitude states
frequency shift keying^fsk^digital modulation^discrete frequency states|symbols select carrier frequencies;data represented by alternative tones|frequency switching^characteristic=discrete carrier frequencies
phase shift keying^psk^digital modulation^discrete carrier phase states|symbols select phase;constant envelope in ideal model|data encoded in phase shifts^characteristic=discrete carrier phases
quadrature amplitude modulation^qam^digital modulation^orthogonal in-phase and quadrature carriers|two quadrature components;symbols choose amplitude pair|constellation varies amplitude and phase^component=in-phase and quadrature components
orthogonal frequency division multiplexing^ofdm^multicarrier modulation^orthogonal closely spaced subcarriers|multiple orthogonal tones;parallel symbol transmission across subcarriers|frequency division using orthogonality^characteristic=orthogonal subcarrier modulation
matched filter^^receiver operation^impulse response matches time reversed conjugate template|filter matched to known signal shape;maximizes sampling signal noise ratio in white noise|optimum linear detector front end^function=maximize signal to noise ratio for template
signal to noise ratio^snr^communication quantity^signal power compared with noise power|ratio of desired signal power to noise;often expressed in decibels|logarithmic power ratio^unit=dimensionless
bit error rate^^communication quantity^number of received bit errors|count of wrongly decoded bits;divided by total transmitted bits|fraction of erroneous bits^unit=dimensionless
""")
infer=G.infer
