
'''

Find color palette based on a primary color and defined Hue, saturate and value values that based on the 60-30-10 color rule

'''




#------------------------------------------------------------------------------
#-Module Import
#------------------------------------------------------------------------------




import nuke, nukescripts 
import platform
import os
import math
import random
import logging 




#------------------------------------------------------------------------------
#-Header
#------------------------------------------------------------------------------




__VERSION__		= '1.0'
__OS__			= platform.system()
__AUTHOR__		= "Tianlun Jiang"
__WEBSITE__		= "jiangovfx.com"
__COPYRIGHT__	= "copyright (c) %s - %s" % (__AUTHOR__, __WEBSITE__)

__TITLE__		= "PaletteFinder v%s" % __VERSION__


def _version_():
	ver='''

	version 1.0
	- Find palette based on a primary and 60-30-10 rule: Primary, Subprimary, Secondary and Tertiary
	- Find palette based on primary color and its shades (darken), tints (brighten), or tones (gray)
	- Primary can be found based on 5 modes of tones: Jewel, Pastel, Earth, Neutral and Neon

	'''
	return ver




#-------------------------------------------------------------------------------
#-Logging
#-------------------------------------------------------------------------------




LOG = logging.getLogger('kplogger')




#-------------------------------------------------------------------------------
#-Global Variable
#-------------------------------------------------------------------------------



# Mode of tones - 'name': [[range sat], [range value]]
PALETTE = {
	'Jewel': 	[[0.83, 0.73], [0.56, 0.76]],
	'Pastel':	[[0.14, 0.21], [0.89, 0.96]],
	'Earth': 	[[0.36, 0.41], [0.36, 0.77]],
	'Neutral': 	[[0.01, 0.10], [0.70, 0.99]],
	'Neon': 	[[0.63, 1.00], [0.82, 1.00]],
}

# Range of hues based on harmony rules- 'harmony': [[primary], [subprimary], [secondary], [tertiary]]
## [0,0] means no hue shifts, [10,20] means hue will shift +- 10~20 degrees 
# Length of list x Range factor (4) represents the number of colors will be generated, 
## ie. 'mono' has lens of 2, total color generated will be 2x4=8
RAGNE_FACTOR = 4
HUE_RANGES = {
	'Monochromatic': [ [0,0], [0,0] ],
	'Analogus': [ [0,0], [10,20] ],
	'Complementary': [ [0,0], [160,210] ],
	'Split Complementary': [ [0,0], [10,20], [80,100], [160,210] ]
}

# list of output color knobs: color_[a-p]
LS_COL_KNOBS = ['color_%s' % chr(97+letter) for letter in xrange(16)]




#-------------------------------------------------------------------------------
#-Button Functions
#-------------------------------------------------------------------------------




def find_primary():
	node = nuke.thisNode()

	hue = randomize(0, 360, isInt=True)
	sat = randomize(*node['sat_range'].getValue())
	val = randomize(*node['val_range'].getValue())
	LOG.debug("H: %s, S: %s, V: %s" % (hue, sat, val))

	col_primary = hsv2rgb(hue, sat, val)
	node['col_primary'].setValue(list(col_primary))
	LOG.info("Primary Color: %s" % col_primary)


def find_pattern():
	node = nuke.thisNode()

	rule = node['harmony_rule'].value()
	len_hue_group = HUE_RANGES[rule]



#-------------------------------------------------------------------------------
#-Supporting Functions
#-------------------------------------------------------------------------------



def get_rgba(node):
	"""Get the rgba value of selectedNode
	@node: (obj) node
	"""
	if node.Class() == 'Constent':
		node['color'].value()


def set_rgba(node, col):
	"""set the rgba value of selectedNode
	@node: (obj) node
	@col: (list) list of rgba colors
	"""
	if node.Class() == 'Constent':
		node['color'].setValue(col)


def hsv2rgb(h, s, v):
	'''convert hsv to rgb, float limit to 2 digit
	@h: (int) 0-360 hue
	@s: (float) 0-1 saturtion
	@v: (float) 0-1 value
	return: (list of float) [r,g,b,a] values
	'''
	# Source: http://code.activestate.com/recipes/576919-python-rgb-and-hsv-conversion/
	h = float(h)
	s = float(s)
	v = float(v)
	h60 = h / 60.0
	h60f = math.floor(h60)
	hi = int(h60f) % 6
	f = h60 - h60f
	p = v * (1 - s)
	q = v * (1 - f * s)
	t = v * (1 - (1 - f) * s)
	r, g, b = 0, 0, 0
	if hi == 0: r, g, b = v, t, p
	elif hi == 1: r, g, b = q, v, p
	elif hi == 2: r, g, b = p, v, t
	elif hi == 3: r, g, b = p, q, v
	elif hi == 4: r, g, b = t, p, v
	elif hi == 5: r, g, b = v, p, q
	#r, g, b = int(r * 255), int(g * 255), int(b * 255)
	# return srgb2lin(r), srgb2lin(g), srgb2lin(b)
	return round(r,2) ,round(g,2) ,round(b,2), 1


def rgb2hsv(r, g, b, a):
	'''convert rgb to hsv, float limit to 2 digit
	@r: (float) 0-1 red
	@g: (float) 0-1 green
	@b: (float) 0-1 blue
	@a: (float) 0-1 alpha
	return: (list of float) [r,g,b,a] values
	'''
	mx = max(r, g, b)
	mn = min(r, g, b)
	df = mx-mn
	if mx == mn:
		h = 0
	elif mx == r:
		h = (60 * ((g-b)/df) + 360) % 360
	elif mx == g:
		h = (60 * ((b-r)/df) + 120) % 360
	elif mx == b:
		h = (60 * ((r-g)/df) + 240) % 360
	if mx == 0:
		s = 0
	else:
		s = df/mx
	v = mx
	return int(h), round(s,2), round(v,2)


def randomize(rmin, rmax, isInt=False):
	"""Generate a randomized number based on min and max
	@rmin: (float) min range
	@rmax: (float) max range
	@isInt: (bool) False return float (default), True return int
	return: (digit) randomized numebr
	"""

	seed = random.seed(random.randint(1000, 9999))
	LOG.debug("Rrandom Seed: %s" % seed)
	LOG.debug("Return Int: %s" % isInt)

	if int:
		return random.randint(rmin, rmax)
	else:
		return random.uniform(rmin, rmax)
