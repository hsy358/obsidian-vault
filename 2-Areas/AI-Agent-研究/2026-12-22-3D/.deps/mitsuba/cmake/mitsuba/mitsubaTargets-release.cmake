#----------------------------------------------------------------
# Generated CMake target import file for configuration "Release".
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "mitsuba::jpeg" for configuration "Release"
set_property(TARGET mitsuba::jpeg APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(mitsuba::jpeg PROPERTIES
  IMPORTED_IMPLIB_RELEASE "C:/Users/RUNNER~1/AppData/Local/Temp/tmpss1bvx1z/wheel/platlib/mitsuba/jpeg-mitsuba.lib"
  IMPORTED_LOCATION_RELEASE "C:/Users/RUNNER~1/AppData/Local/Temp/tmpss1bvx1z/wheel/platlib/mitsuba/jpeg62.dll"
  )

list(APPEND _cmake_import_check_targets mitsuba::jpeg )
list(APPEND _cmake_import_check_files_for_mitsuba::jpeg "C:/Users/RUNNER~1/AppData/Local/Temp/tmpss1bvx1z/wheel/platlib/mitsuba/jpeg-mitsuba.lib" "C:/Users/RUNNER~1/AppData/Local/Temp/tmpss1bvx1z/wheel/platlib/mitsuba/jpeg62.dll" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
