"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                template_options.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='template_options.py' company='Terry D. Eppler'>

	     Foo is a python framework for web scraping information into ML pipelines.
	     Copyright ©  2025  Terry Eppler

     Permission is hereby granted, free of charge, to any person obtaining a copy
     of this software and associated documentation files (the “Software”),
     to deal in the Software without restriction,
     including without limitation the rights to use,
     copy, modify, merge, publish, distribute, sublicense,
     and/or sell copies of the Software,
     and to permit persons to whom the Software is furnished to do so,
     subject to the following conditions:

     The above copyright notice and this permission notice shall be included in all
     copies or substantial portions of the Software.

     THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
     INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
     FITNESS FOR A PARTICULAR PURPOSE AND NON-INFRINGEMENT.
     IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
     DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
     ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
     DEALINGS IN THE SOFTWARE.

     You can contact me at:  terryeppler@gmail.com or eppler.terry@epa.gov

  </copyright>
  <summary>
    template_options.py — GoogleDrive skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def template_options( ) -> List[ str ]:
	"""Return Drive query templates.

	Purpose:
	    Expose the supported folder, text, name, and MIME query templates.

	Returns:
	    List[str]: Supported template identifiers.
	"""
	return [ 'gdrive-all-in-folder', 'gdrive-query', 'gdrive-by-name',
			'gdrive-query-in-folder', 'gdrive-mime-type', 'gdrive-mime-type-in-folder',
			'gdrive-query-with-mime-type', 'gdrive-query-with-mime-type-and-folder', ]
