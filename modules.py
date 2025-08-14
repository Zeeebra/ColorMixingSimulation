import math
import matplotlib.pyplot as plt
import numpy as np
import random


def mix_rgb_3colors (c1=(255,1,1), c2=(1,255,1), c3=(1,1,255), ratio = [0.33,0.33,0.34], concentration = 1) -> tuple:
    """
    Mixes three dye solutions (coded in RGB) based on a given ratio.
    Each color (mixing color and resulting color) should be tuples of (R, G, B) where each component is 0-255.
    The color-mixing process in solution should follow subtractive model (rather than additive model).
    The Beer-Lambert law (please check and learn) is applied: we are adding Absorbance in each channel linearly, not adding RGB value linearly.
    Actually, we need to convert sRGB value to linear color value first (R -> R_L) using _srgb_to_linear()
    Absorbance = -log10(transmittance), and transmittance = (R_L/255, G_L/255, B_L/255)
    After mixing calculation we need to convert linear RGB back to sRGB
    """

    def _srgb_to_linear(u):                     # sRGB (gamma non-linear) to transmission
        u = u/255.0
        return u/12.92 if u <= 0.04045 else ((u+0.055)/1.055)**2.4

    def _linear_to_srgb(L):                     # transmission to sRGB (gamma non-linear)
        u = 12.92*L if L <= 0.0031308 else 1.055*(L**(1/2.4)) - 0.055
        return int(round(max(0.0, min(1.0, u))*255))

    T1 = [_srgb_to_linear(x) for x in c1]
    T2 = [_srgb_to_linear(x) for x in c2]
    T3 = [_srgb_to_linear(x) for x in c3]

    Abs1 = [-math.log10(max(t, 1e-6)) for t in T1] # Beer-Lambert law
    Abs2 = [-math.log10(max(t, 1e-6)) for t in T2]
    Abs3 = [-math.log10(max(t, 1e-6)) for t in T3]

    Abs_mix = [(Abs1[i]*ratio[0]+Abs2[i]*ratio[1]+Abs3[i]*ratio[2])*concentration for i in range(3)] # Beer-Lambert law

    T_mix = [10**(-Abs) for Abs in Abs_mix]

    RGB_mix = tuple(_linear_to_srgb(t) for t in T_mix)

    return RGB_mix


def ratio_pool_gen (c1_lim = [0,1], c2_lim = [0,1], c3_lim = [0,1], interval = 0.1) -> list:
    """
    generate a pool of color dyes ratios, all 3 ratios should sum to 1.0
    smaller the interval is, finner the ratio tunning is.
    """
    c1_ratio = np.linspace(c1_lim[0], c1_lim[1], num=int(round(1/interval+1))).tolist()
    c2_ratio = np.linspace(c2_lim[0], c2_lim[1], num=int(round(1/interval+1))).tolist()
    c3_ratio = np.linspace(c3_lim[0], c3_lim[1], num=int(round(1/interval+1))).tolist()

    ratio_pool = []
    for i in c1_ratio:
        for j in c2_ratio:
            for k in c3_ratio:
                if -1e-12 < 1-i-j-k < +1e-12: ratio_pool.append([i,j,k])

    return ratio_pool


"""
Some default stock solution dyes, we are going to purchase the exact dyes, so better use them as simulations as well
"""
fuchsia = (253, 63, 146)   # Fuchsia
neon_yellow = (255, 255, 1)   # Neon Brite Yellow
sky_blue = (135, 206, 235)   # Sky blue dye


"""
Generate a pool of ratios for 3 different dyes.
"""
ratio_pool = ratio_pool_gen (interval = 0.02)

# pick a random color from by randomly mixing the 3 dyes, and use this color as target (customer request) #
target_RGB = mix_rgb_3colors(fuchsia, neon_yellow, sky_blue, ratio = random.choice(ratio_pool_gen (interval = 0.02)))


if __name__ == '__main__':

    color1 = (255, 1, 1)   # red dye
    color2 = (1, 255, 1)   # green dye
    color3 = (1, 1, 255)   # blue dye
    RGB_mix = mix_rgb_3colors(color1, color2, color3, [0.5, 0.5, 0], concentration=0.2)
    print(RGB_mix)

    color_show = np.array([[color1, color2, color3, RGB_mix]])
    plt.imshow(color_show)
