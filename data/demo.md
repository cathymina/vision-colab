# Synthetic demo notes — not official SYDE 671 materials

## Camera projection
A pinhole camera maps a point (X,Y,Z) to an image point. For a virtual image plane, x = fX/Z and y = fY/Z. A single image generally cannot determine absolute depth without additional assumptions. A vanishing point depends on the direction of a family of parallel lines, not their starting points.

## Image filtering and sampling
Convolution combines an input with a shifted, flipped kernel. A normalized Gaussian low-pass filter suppresses high frequencies. Aliasing occurs when a signal is sampled too coarsely. Apply an appropriate low-pass filter before downsampling to reduce aliasing.

## Stereo geometry
For ideal rectified stereo cameras, disparity d is the horizontal coordinate difference. Depth Z = fB/d, where f is focal length in pixels and B is baseline. Larger positive disparity corresponds to smaller depth. The relationship assumes rectification and consistent units.

## Least squares and SVD
Least squares minimizes the sum of squared residuals. For a full-column-rank matrix A, the normal equations are A^T A x = A^T b. SVD helps solve linear systems and estimate a homogeneous solution to A x = 0 under a unit-norm constraint.

## Optical flow
Brightness constancy leads to Ix u + Iy v + It = 0. The Lucas–Kanade method estimates local motion under a shared-flow assumption. Weak texture or a single edge can make the local system poorly conditioned.
