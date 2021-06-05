from cx_Freeze import setup, Executable
setup (name='CPSYSDIB hooker',
       author='Y',
       version='2016.4.24',
       description='CPSYSDIB hooker',
       executables=[Executable(r"..\testSetWinEventHook.py")])