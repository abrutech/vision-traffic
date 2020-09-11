import numpy as np
import ctypes
import os

C_FILENAME = 'ctypes_example'


def interface(fn_name, in_data, num_limit=1000, compile=False, C_FILENAME=C_FILENAME):
    if compile:
        os.system(
            f"gcc -c {C_FILENAME}.c && gcc -shared -o {C_FILENAME}.so {C_FILENAME}.o")
    libc = ctypes.CDLL(f"./{C_FILENAME}.so")

    in_data = np.array(in_data, dtype=np.float32)
    out_data = np.zeros(num_limit, dtype=np.float32)
    out_len = np.zeros(1, dtype=np.float32)

    getattr(libc, fn_name)(ctypes.c_int(len(in_data)),
                           ctypes.c_void_p(in_data.ctypes.data),
                           ctypes.c_void_p(out_len.ctypes.data),
                           ctypes.c_void_p(out_data.ctypes.data))
    out_data = out_data[:int(out_len)]

    return out_data


if __name__ == "__main__":
    in_array = np.arange(100)

    out_array = interface(
        fn_name='interface_example',
        in_data=in_array,
        num_limit=10000,
        compile=True
    )
    print(out_array)
