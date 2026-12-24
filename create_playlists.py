import time
from ytmusicapi import YTMusic

# Options: "PRIVATE", "UNLISTED", or "PUBLIC"
PRIVACY_STATUS = "PRIVATE"
BATCH_SIZE = 50
SKIP_EXISTING_PLAYLISTS = True

PLAYLISTS = {
    "English Love": [
        "pfYFVKadTjk", "Qln44b87CBA", "ydZWGdvtaRo", "FaRI1Mr70WQ", "2A1GryNreGA",
        "ispxjEqpy74", "YPeHGoGhHxg", "uV_5eEvamoQ", "TlrNxJqODBc", "mEveOIoiHg4",
        "qDbx9Zflixw", "jhm7fvT0X_c", "OZaHk0h_axE", "X7LSV_hwQtI", "pH9Dny1XGuM",
        "h1R_DoV4mts", "SlbfAYvA_gI", "WKZO-CWeOVA", "RWqXVOUgfxs", "phWK5AFcQl4",
        "76KB9aTYN3k", "Wue1K99wPrE", "oxIwIf7lqzE", "EAnLyHsc3-Y", "NolnrjKXCpA",
        "RVDCeVG90Rg", "kPlSyYtE63M", "-lZON8u1-_U", "sIJfxXGcRkg", "eJ1NxfmWMnI",
        "CnEqrgMlWLQ", "MHCsrKA9gh8", "6FewJvQDTmA", "u3iR6FP2RpU",
    ],
    "English Sad": [
        "hUKe6gihtx0", "bO-pl3WBziI", "Rbgw_rduQpM", "lH-_GErw2CA", "90DKXLbzLto",
        "zDKG9LhxjFQ", "fQ5MD3H5kBA", "CWqdowLFRKw", "wPY6dOC-MDA", "j04GHwk4eHc",
        "xW0qn2Ez_FE", "oY8pxDSJhgc", "fhLXgehFprw", "iuINiqxtjhI", "Ro0vTEuSUuo",
    ],
    "Bengali Love": [
        "KAn1SIGQrME", "mP7fmRzzlj4", "LIs21anNd9Q", "4CXkQSvcSTc", "VvA3eWLvv5o",
        "rDzFL0L2T_g", "Fdq-hij6zMI", "fezZdY4sW0Q", "nh5xMrBLmAo", "oDztkgTaL-U",
        "PW6SfNsYjXs", "UylCr4evxfE", "t7YMRMJsJAk", "E_PzgHccfj8", "eXev9xv-Xc4",
        "5M6mpwA7yvY", "uvfnfKFc13I", "SfKC1mu6dQU", "gUCRIZMOBng", "GtB8sLydQ7w",
        "L6BKPJ0BPwY", "LjlFX9EUe2U", "nxTF9Gdb2m4", "StDq3Xpjp28", "aTrqSCjO9Cw",
        "VRTfx0CwJng", "FBLh5nogo-0", "1pVVHIUY-z4", "nEmg21zUZFM", "P1hoV9m6J2g",
        "dTW_WJ5F0A8", "4IWOO9luQr4", "SKZlHpxAwTE", "kOrZ5-bGEAM", "kpq572hbVhY",
        "Bad_pzt4xbk", "Ev1NLm7Kd4g", "6R2xyJ50fzo", "vGm4PF6hscU", "lXYY6U4ypxc",
        "QXbUG5Nwrsg", "h4mn9jPCOJw", "O24OpHkchgE", "TOxPuSSfPak",
    ],
    "Bengali Sad": [
        "tdXU9ZhVmq8", "ASSmU7z_xw8", "PfHJS7G4Tbs", "PVrxbl35mj4", "dToNXYlNeBM",
        "ICI5qpHI_ik", "LSUPc6412Ao", "n5C3mcUjqz8", "JPKmMYPD-cU", "OVlVQu7Crgk",
        "-r75lMK29Hg", "RaUohjYt1Dg", "uxdcimgc7PA", "myCiUTJkyx0", "GVHz4KVazqM",
        "rz24j_LrezI", "hdPZ0AUs6e8", "e52Ysc_bl_s", "G1XrlgTOTjo", "9DjeWYS52kY",
        "SEPEpvLQVrY", "pIIUi8XYR8o", "bT93aLkHtiI", "6r4qTcvl01Y", "eLpLWNHkofY",
        "rbRBNXW6ZFE", "IqEbTigecnI", "T-avKeB-zy8", "kR9Zq9b2DX4", "O21du1O7BcQ",
        "zt1z2epLJic", "Y9yQcVCK4GI", "mpPosjtu2PM", "Rnnr2VteISU",
    ],
    "Hindi Love & Soul": [
        "48VuY2YlPvU", "20uX919ygzk", "wqaF_so8RJs", "9TwFXWw0cWE", "k8bXbFBItgI",
        "TKWbUs1zQMY", "YMD1ca2yLBs", "xbnvuaVCJC8", "GJ4vD3guc7U", "OtWjS4I2ojU",
        "Idn7etEoimg", "cTwjbvaW58Y", "uPA1r4lul2k", "_ofFkIYi00Q", "8gq3S53aH3Y",
        "5JYsSyCxsko", "cMCVr1lFbYI", "Kh49Zqa84IE", "bkmwJkv3QTo", "kX_QK6T5_4E",
        "hdotk7J3yuY", "OUilrtigWGg", "tP9l-bm_uAA", "M3c78d53Kkc", "DOGP2dYUGE0",
        "6CSnTBn8xCo", "m_9NIvPk5x4", "xe6tbJ2Eojs", "TFayna4SmwQ", "ARUXm_p7EeU",
        "OC2o2ElQLDU", "6fA0k514aB0", "7ywLKoGZWpQ", "Plk4RwuMzgc", "iFCAweicf_o",
        "my10LDKkN3U", "qBu1QxDAkxg", "eKFOQS_cQyA", "pRDjwfZMBDY", "V7LIAwCziUk",
        "W-DwNBbkU20", "guFs_hz1dlA", "_5m5d9BA_hU", "4IAnSQKUC5Q", "kCgN_xD0qFY",
        "sJV8kbT1MEU", "L_11_TqiTFw", "woREOsHLiCE", "SBOwcGnwuKM", "5Y6x1UHCpJk",
        "ZbG6CHXORT0", "4uOLIWywofs", "1gcG6j_RD1k", "tYULFA8ijyo", "Y_r9ITIIETo",
        "s-AkvmkL62c", "bYeWpWErEeo", "6zSzJDI-Br4", "0V-F6qmtHb4", "xdBYFYPLDVI",
        "Q9xU8u2vPXk", "SFLk2cpFkAQ", "x7zj4UnIQDM", "dLAYG-TjnVQ", "MCU4IzEtg9I",
        "CvlWnG1yiyQ", "GZdDYRnJVQA", "uT_HXrrmHX8", "nJqSvLRpvA0", "_ZfscOsVj3c",
        "Hu5l420BreY", "L_tWZaTX5hY", "Wqu4MRQOgyo", "VaipBD_WCBU", "MmwNt3yGHF4",
        "fmFVBrdXijI", "Llg_L9B3068", "k8hpaXubbPY", "8U1rtntPRK4", "Euf6ZjZm6KE",
        "i1o1p_DD6TU", "73XdHut8Kl0", "dtLyZnW-F6g", "KrJ5c-Egz-U", "i7rwetV17n8",
        "N7QUCbVzaP4", "3HLveFl0A30", "eyjQKr1zslg", "iyGLKgrtZDM", "MKJMR0xCTnA",
        "twSqQQLRTYE", "0UkS0kwSRxA", "62G9ZQonI6o", "zF__t5rncvM", "ioGpf5cUsm0",
        "HcOBSj_uSvM", "iUlQ0mfSM0I", "dfWBmrc3ZQQ", "slN2QlYr_-c", "3fK1CUHh-Ag",
        "c5HKQP8g1fw", "iT3zfv2K42k", "u-spF5nPtb8", "NUBYJvw42xY", "i39m8Lp-HsI",
        "pA8rIGW6DKo", "mVPQqniO3bg", "B3lWJIyVTZ4", "8QfI0IwumLw", "u9skztd8gLQ",
        "QRel9gLT7l8", "w-xUb3G2px0", "xxs8dIY9X5E", "F0zia-s-O4U", "pgHfWrPDj-s",
        "v6lLNwG8vxY", "CxMnk-W23YE", "s6NIow6FcRc", "JWLIPq0Fwsg", "R1lxJ39jA-E",
        "y5_Bu-0b_io", "wuF-o4C79Vk", "Lh0-ceUI2Ig", "9c14aSC2Llc", "To_LnyDWPfE",
        "E-2dyfaazK0", "9Pm8M7Rbp-8", "UVR8KTv0bEs", "64QtQvnEBrk", "0lH2MHzarGA",
        "mzNWUL7s1_0", "dvDYqblsMz0", "pWQYB-fcsIc", "W8RcTJv5mWg", "jRK6rJRdhb0",
        "lG3RpIqP3CU", "Wzbmr-MN2oQ", "P-hDb6YrSrg", "L3WHKZxfps8", "np4_775OMxU",
        "IoTMIAKDrBg", "HKcA_Zg7EZU", "9zd6_GHV5aM", "yauCrQoC_ew", "wemJwGWUFuA",
        "5QIOXPFOkOg", "9kslDJies2A", "mQHq28Fdu1Y", "2gu4TA6Zvzs", "e1J8h8uzqxg",
        "9oabZh_aLrc", "Iz3jYrmKAwk", "1mylRSRqNVc", "F630gV7Lp7M", "kwjp52YYlwQ",
        "LN2TFOQ-6tI", "CkAXmDgnX3k", "haIPUUKQOBQ", "68Xh6j__cSM", "F1XqsGAyUQU",
        "4AuLGM3uGAA", "HU9aD1Bqu-U", "GMl8CvLhy6I", "MQsxNpPjAPQ", "3zx80DimU7c",
        "I83d_hpluLw", "HiILqTEupto", "TVbI55pDdaI", "4wBD7qslW4Y", "iKopExw_3Zg",
        "Wp5v9Kay5CM", "64lEY8jj4RA", "7lsSuzfkcvw", "q3HNo5a3ol4", "v2EYFtXR2kY",
        "CEZ4R5H1uM8", "fv4A5WsJ98A", "7SZSmyIAG6Y", "J9UmpPw521E", "VsmobI4QI9Y",
        "c-bxt-Rg6PY", "hZPWy9LGmYg", "ofbMvggTccA", "yN_-vWWWI2w", "9XCQA86WPP8",
        "AzTpQglFjRI", "HJk9hQ5NVZ4", "lZYEUUaasDQ", "iaRegSnNZU0", "YMWlRfnCgg8",
        "ihiQ4TsUFh4", "xzgEykx-u84", "7DLpn_n78dI", "EK8IdWyztLo", "41aFReksDAI",
        "iY4x5QZcGZA", "ii7960Cz9DU", "HYVyB1aDTMA", "k3HOQLK1OqQ", "1ZkN7Hkda4c",
        "EyIeGZan-jA", "lYXi7bpKIm0", "0OsEdJ6BEtM", "EIQNaIaOAoE", "EXkk29UUvC8",
        "cngw8b2aTwg", "Y9EJH_3dawY", "9Zpmpln76vE", "9Cp-hNvSWZs", "NddBfltTNdQ",
        "aVPwXQgY2QI", "if7X8G9c3t0", "qnQCd_nZn_g", "jAnWrlSuE4c", "zP9n2ZAS28Q",
        "eIdXfodvdW0", "UIKzGcNjAvg", "ZwU45ZSaTpw", "ICcGU7BrSvQ", "HK6pYhJlss0",
        "FY9THG4-spg", "Y8vGxkHEKG0", "Ys6iPqfvmI0", "EDVGYOdGLUk", "JhQuYZB9Vr8",
        "ibxa_uLEncg", "sgyS4xaYLmI", "xm823zJ5q0Y", "Pf6G0W0ikAw", "ClpI4X8c64w",
        "Xb9FtgB4358", "rA9ZoUzdUUU", "nTxUj28c74I", "LY2zVIljGIs", "yiJ5k2vBtlw",
        "YpmDijlYOSM", "0iZZOaKnqEc", "CUj6SUkpMgE", "SLhpVVuY7D0", "mnb63Ymvg_g",
        "1s0KwuU5e4Y", "kykxEHw2KBk", "ZFz8wkbcmAw", "rwf8LyxIaRk", "NhAlCP401gw",
        "ke2yfHyrjR8", "NI1mPv82Rv0", "yyMoAw4LnrQ", "GPgv75iaxmw", "c1kRdkq31XY",
        "Mmg5KjwUf0U", "_9FyH8PmRSU", "AsLPGPs5iQk", "EQxEms7gnqs", "b8VXFul_Tzs",
        "K8P4_3NZsKs", "lOBmToX9gr8", "0780Oz21Qtc", "8frsQNxGLR0", "u5DCgnh8S9M",
        "dZM5gZwXw4U", "ZMqSJZOnS40", "MzKvcV0Re7U", "bbroly6xXVA", "2g-p76-r33I",
        "LvEamw9flNs", "piUHBTXsoiY", "Bxw8g7pgwRo", "2Auh8lkK0RY", "yF2bRe2oCd8",
        "yJt2toIQDBM", "gOSM2dEqwsE", "ZCRL8V0ZkEA", "NVvHyXU_SBc", "C14askJ1tO8",
        "kysjHHj5GQY", "tNc2coVC2aw", "tCt_1cuj4Zs", "mnDH92gVmDk", "GHg1efrmxtA",
        "7Zba_6wwOis", "h1zchKhvATs", "Gs08q9Gb19A", "6vLY-vpmIz4", "s5_m9PwmwmE",
        "-3KT1f7WZIo", "XlmxRShTdaA", "Dxg4vhAdCeo", "S8_wnPW7dUc", "E9zWVQypoSM",
        "qVbG2S3Av_w", "sJ2cDsopCV4", "J8iTwF-ZNvQ", "eW8nVHIrNmQ", "GKgawB4IdXY",
        "aFDF-83RJJQ", "GfsFruE-rtk", "gkUHEUDWsFI", "CdrGvbWV1NU", "NJAv_7lHUIU",
        "JeiZTnRfrbM", "X_i-iIcz1d0", "pUwpLoLlzNQ", "lel1CQF15Rw", "N0ngg3KnFVs",
        "tbrcMC1k1i8", "GvXEfximCgA", "TQqBjSAK52s", "WnWoBGvTwmA", "3Tg-t3l8K4g",
        "TsCCCOlo-aI", "bc7C89uXltg", "8pfdxZAvKoU",
    ],
    "Long Ride English": [
        "g33-W9t2q2Q", "RH-Rco7s8v8", "UpmSK1GPlBc", "65xX7zyr-fA", "gxp3R7l1iSk",
        "jYoK8xTybBA", "EO4_qL7GCHQ", "seJ83vfHoIU", "5DF9aRuiOZo", "AVN7SJkNOR0",
        "i1IKnWDecwA", "fWRPihlt2ho", "En_6WWOWh8E", "QFZIpMnprpQ", "l58wJ6XrfRQ",
        "cqgIWsjE_dk", "A1uES-ZzseA", "Kf5pXDhx5Vc",
    ],
    "Long Ride Hindi": [
        "-Vg7fKQtY8s", "PBY2vM7dkzE", "FlrgiC-cWJw", "FCRUrHJW468", "zfWlGsiFDzk",
        "GHTg-EzUr4M", "SccjeyVlo2g", "hSenVvHjjcU", "XN2NhtLlM2k", "KqOPortwoQg",
        "4_5nScdQiWM", "guUFMxQ42gA", "tCi7566EwE4", "TdO-LjmAed4", "F7QSSrzm9jA",
        "gDOGVjUdbLE", "m_n37LvyAW8", "Oyu1myRjhZg", "wkVFYwbrL6Y", "szRmAJYn07o",
        "BUgTFIrYkVY", "bg2hqxLlsvE", "Dorfmg7buTE", "c3h_rY2xZU0", "pEeLw837Kjg",
        "HP5NlU4TDYg", "60ZbJri71M0", "ii9KLQoV78I", "MqEPQGcSeYk", "7xzZhyURjdI",
        "opwZ_PJ-F_E", "D2t8buu_7tU", "G8a1lz10H-Q", "gv4bdRZZv5Q", "Kf781IbMQXk",
        "pnJriqNxpcc", "WwvVUbllNkM",
    ],
    "Rap & Desi Hip-Hop": [
        "IBkT4Yww7zk", "hzpazXpEC4w", "rYNTjzcGz2Y", "7zuaZX30YCs", "EF__3PeJSJo",
        "v0pbsJ7cePE", "L-DobT2KWVs", "SBk3O1L1sZQ", "glKkwTl8ty4", "9r6DOgC_U00",
        "2DdcTYG0-bw", "NWTf2uVzLyw", "PguUNvADv0A", "AaxFIY-cWH0", "RBwdK1ezKkU",
        "UCUubtVFbtY", "cVezsDdVYKM", "TUs1xyL3cvE", "RlMrQvSMnhQ", "3uIKU1rOHkA",
        "hJ_6rFhEUys", "RFEVbcFgJdU", "9Jjz_AzC6IA", "Va2efwPb8Ao", "foWTAsJV0g8",
        "xe7JzRgpy7M", "zLXL48BsHS4", "FJS1lhVn7u4", "hVtrphoaCes", "bFMj4AiZ094",
        "AfJKoGglblQ", "A7iB6lVeFwc", "Wvcexqq14AM", "TUt055_Yqew", "jWfNlCxjLoI",
        "2FOg-DfPiYg", "biMmaAggmjs", "eLpS42vIli4", "wXOmLMD-rag", "P4WXGN-OoNI",
        "fOt5gw9dZhY", "2N-dz8Fh-M0", "l9i_jJhoXGk", "hYBXLr2OEAo", "wxi2dKULq-M",
        "ZyycpwUTSxY", "s51iRGmhEaw", "m14iYFHcU_o", "AYjj4YF4r14", "0zmIgxfZz0M",
        "0DS5jYQeiw0", "eNrzgujJMfs", "x1PQu2PmYKQ", "koFgaTrNmFc", "9g8zQ9Txmnw",
        "nUAra7tddLY", "9mH-57TvCGo", "nL17n6lDFQQ", "57BIO_XLTPk", "rtqIEDTDU20",
        "9Wa08GisGCc", "jZgNz4tida4", "kqTywMEVxgs", "fNnQN8dfJrA", "X4GKNDy6zk8",
        "wV163TIQFyc", "OxFe0swkrrk", "dlYHl0ve-Mk", "sRO7jpggzvE", "cie_hTOhyPI",
        "zQX-eWgiciY", "7TvzOSpUlN0", "TP8XjyD6fA8", "obQXoVkRxPk", "z2M0FK-Imx0",
        "oXtIFNbRrKc", "KxaDLh3GVq8", "q3VsMT457tE", "PML-mEABYPs", "m6i9dGJFQR4",
        "BTff_oBREW4", "SCzF3gR2oeU", "ayyXJbvsIZc", "brXz6f3EPFM", "sQqJoq2E35Q",
        "mUi-C4-yCiM", "Kf9Xns-29ys", "0mV68mtKKEM", "6SIIFg4RaPA", "imaDr8QausY",
        "gXzcSAM0R_s", "FWOsKShDz8g", "LVlTuTvvFv0", "fleRTFNeQNg", "-ZA-4_oli68",
        "8K1EW0X2ydI", "Hx8KFhWkEP0", "AR-cqiYyqZE", "8WP3MBTAPMc", "cN-W2o9nHB8",
        "pcU0haHqhgw", "9t9B_j5LIHM", "2WhcMEubvdk", "3IoYX3ML3CM", "OfSCuAVpLnM",
        "XhuMQLDriJc", "BvqqY8_vPXE", "otyh__BNzAg", "QmSrcd4Xhy0", "6Zv9mSiZGBU",
        "g12hFFO6KCI", "YUAqAipR-54", "Jye_NpDzhjc", "TxSaTeEpVzA", "T6TfLviDBLg",
        "ogQsjphZg1g", "Pch3fOaEvhI", "2KgJp-i3tq8", "y9P_OsGIbmw", "4f-vBrsJTnw",
        "CMbU8HWgTVE", "C4jfOzri91M", "7MX15ers-OA", "zA7scV8P3zg", "OGg4Z0GgfmA",
        "nXFZGIJNHw4", "ju4KQT0wL0I", "NSnqt30VrHE", "_OjHPM5NrEU", "-l14L87ZnKg",
        "WGWLC8H4UMk", "EuoVT4PJqng", "HuCmZ1VoEQ8", "ajB-9kn8Ch4", "iZmheYwoSEo",
        "q7HF4BRRhEs", "CwWj4LSb_kU", "9SoY4BtR8Pw", "3hVK66ILsYk", "thS3-dmUvlg",
        "zWOs9xmJ9D8", "UzwTBpmFS6s", "rXoReWNm8Zo",
    ],
    "EDM, Phonk & Bass": [
        "Tgz2OshpnTQ", "uzcUJcqGQPw", "0bAF189Rf2U", "7QPlmURTu8o", "w_V9upAYDFE",
        "qveCkmte2DQ", "w9diSR548YQ", "DWv8ZkHpCx4", "dp6cLZisGuA", "Qcawj3O6t0U",
        "XfUG8gunQkw", "_aeg1CQerOY", "nAYulW88V0I", "lM4v4sq8ypo", "YY2BjQ7wv-o",
        "etLwDMHcDgE", "tz1ZHP3UYbE", "dKs0_NJYHpo", "S8ot02didgw", "qexm4g3JCTc",
        "iwbCwGkFGBE", "ZB0amc1TZ3Y", "10_UptkMxzQ", "yiH0r4TNSio", "obSOjehC6SE",
        "2Zral-FRu8M", "QX1KRphxnQc", "3pW4PrhFiLc", "nikFWX2y7N0", "U3dBwiXsGcc",
        "87Nk5cVwD9A", "cPO2ZEDczis", "5-_i-6js8hE", "drz6RoWRQXs", "wsXptjjXxLs",
        "iV6SDdKsCrU",
    ],
    "Party & Desi Bangers": [
        "Fe7fIZI-d2o", "5LFB3qdmZBM", "FMss-dQyrIM", "t5IzCyDZmes", "66UpsZSUsfo",
        "DPmlt4pZLRM", "obeEgQruNTA", "UOfSRvg9zwY", "nXrFeFW0YoM", "pSVbF6DGH9U",
        "Y2_hKPShcpY", "ECNM4_AmBW8", "o6ojv9uUezU", "4ebosVDR8ak", "GvopEaPnMx8",
        "AWhd6xrLtHM", "4TX-48l6QI8", "VwsTZO_Tcv4", "S6DhdT0NAzI", "jKT90QvZyR4",
        "Jk8XICsN0qQ", "EgIadOqK6pQ", "yqH1KTbteCI", "ERzI3g0Y-u4", "7s-uPDOEV-g",
        "fHUEl3TAPOo", "7vwlX3jSToc", "uXlkjqPmZ4A", "iNfeBatlEp0", "o7Rkbf-O2sY",
        "WLZkB9O8XNA", "IQ8JNfP3Thk", "EhPSaaMx-3s", "GJ_7gKOhcZU", "FM2ykrYbzqg",
        "y0jI7GYzSok", "Ev3w94r5O1U", "pdSbXTiL7tI", "w2NQ5xM0SEI", "NXEIW4e3sOc",
        "8R7yYAUD9Dk", "H34tfSIYUWk", "F78yy2XCtcM", "w9luVSUUHK4", "74u3q-DtDGY",
        "gDRL47NzG5o", "NTk5CHmO2vA", "vsrjh8ip9-0", "zTtBTVvFb2g", "lL_bFGPJ8xM",
        "E2lX1ZovtcA", "48ydDUQ16RE", "5iPf3O934hY", "nV8Guiirb14", "JDfz5tN4Se0",
        "pnP_t-Xl7rs", "gG-lFrCHIGc", "f2vezdxC9WU", "oVf9zIEqstI", "kYwpzo774so",
        "xINxNRWj45A", "5fU-94bz4Jc", "XTRSST6jSEY", "64eIRd5SgZg", "gyz3UJMiCi4",
        "QS3KIvT6YBY", "Ag_FZ1fblgA", "ay0zlj9SIFY", "09EOWqaU-NI", "BlZjTxPAmKc",
        "8WenI2PDXSk", "OsfAnsMY21M", "okSStw93LpI", "S-oC3AhnhjI", "W8OoagONXmg",
        "kAH2bhZhU-4", "UrGk3aUrVF0", "vJ29GNQ2CBU",
    ],
    "Rainy Day": [
        "rXjdSr276ZQ", "VTQ0b9le_vs", "K9eb0ttT5Rg", "xWoBXklnh_A", "IPe2aWiyoas",
        "Xa0pIKiCF9U", "YkyhF1IA4ug", "r7GR0Ijx_nQ", "UkZxYRcpC5w", "t-WY9dBpZTo",
        "RhIfOIVB7pQ", "DXiS8JSKJXE", "UMRAhxxBO-E", "ycLMeiy7SRQ", "ERXZcApoSKs",
        "VHgjrnS5YG8", "DhSkW7RhBm4", "-BJt4fCAtZE", "D5v0P2-WLSo", "2vNQWCd67Zk",
        "VeXViY_PVtw", "OOYQpi0wC50", "a9Gn0QUkjaM", "LzvrxYJkY5I", "OnqfFvsB4aw",
        "yjLRcduVa8k", "ooH9UqewI7A", "pL8R1Q-tx1Y", "SAWnH1Zkogw", "Ha4fSclVanI",
        "itQ9EpzaeXw", "RmwJN_ZSp8Y", "915Qsil4bWY", "E79bqRnE14I", "9zRcrvekClg",
        "fDNKinYJowI", "iPe2K-RRcT8", "R6j8-MIXc98",
    ],
    "Nostalgia & Throwbacks": [
        "6EFY8ot1vbE", "9I2yawu8LPQ", "foEUtbLVBgw", "l3ijiXdlR1M", "P0YdL4p7aWc",
        "qfbGAWK-SGM", "lg4R-_QWEUY", "gLBoyzFnAdE", "wM7W0WFVbgc", "VMSNq_wtBDQ",
        "GPvCVzD70Zs", "jgnYgXh8QyQ", "xZvpxetGP1I", "H_G-kvMxg3Y", "EgAOqt8I5ac",
        "rCwnaOQJoms", "FYHKeHYlVA4", "IQJwEIQ7h04", "ZNSEQXAfzXI", "WnnLiBgzsyM",
        "-NqdYdxuHqg", "XrzpvCZTizc", "RjJZ0u63E-c", "LK3iVuDpXIA", "CkZMHQCjCI0",
        "lnY-RsN1Hr0", "ZRjjLU-FidU", "-y0ooKsJ0T0", "D49nMgP7Vzc", "zg32jRaA8fg",
        "Js2oH9OChj0", "W2o_HupXq1g", "s_GR_TDK07I", "Ne7tcjXTPos", "C0S0PMpNybM",
        "bVH30muswdw", "1aQTCPxZre8", "93TW692tQb8", "HUlpRz6q33g", "5U5Ru0nTiUM",
        "_64xIDqD8yk", "707t7l-ooBk", "AsieVqOTRs0", "c3a7aq1Ic0I", "_RZwGzElnIs",
        "BLNHOgy_HCI", "LPYutSWiG4c", "Y6FWFKXu1FY", "AvMgfjv14B0", "TxidHVpm3ws",
        "FmMAkGeUl0w", "jbtF5YR6hNU", "khbeNdxgEVs", "wpka0Q8hlXc", "pqBKTLnowdM",
        "2CAiycLVy7s", "vXXE9ZhXTuI", "-xjhuuVXcF0", "yyYpmJx8zuU", "cGNcjqXe87U",
        "12KGtUu4xhg", "oeYgD5w3NQo", "01HR1uP4kic", "djDLB6k7ckM", "LH9REAV5UzU",
        "9OUurVdRGsc", "7R2sHu4et84", "sagCeme3FyE", "rXVot29Ez6Y", "SGFXdO-AjU0",
        "MoJVzTzixzs", "fq6bNzloXo0", "55UJumsI1m0", "zua9FeGzTJI", "YTistmasCEA",
        "UU4J20swc_M", "go3xU6g1k00", "_yOrZ9dKAzI", "3kVuSoZZPw0", "I94fhjQ-U30",
        "rM_sAGidaic", "SiRJw4f_ufc", "FDyWuL6lq6w", "QwJjNysHVhM", "smKgVuSB18k",
        "XPu9ZE4Onzc", "r9eGi0rVxBw", "Jkj8c3kvpBo", "Kt1tzMHYJ6M", "cr4Tz4JEP40",
        "6DIuKEWWEg8", "mUisIKGTkVw", "12pMB_mCBOo", "kxLkADIIFqg", "3chj4ooasmE",
        "rdOM4unXcPs", "djd7PcJTC_E", "_trU-Wt9ucI", "tYHrT837H0M", "oNkg0929ZwA",
        "aG7MaqtWxT8", "5JOApjIhofw", "grwFmB1pmWc", "wQDx6L-t-mk", "DEatLVqGuTo",
        "cK9h5PVzRpk", "ddWkP5I1JRc", "DGgz_C2rn68", "_65_c-0ubCw", "OiqiOKyeO8A",
        "qO4qS1U6gbc", "TLoICmZ44gw", "zKOduuC6H4c", "-qsXaVlp0eI", "_TJZaE0FkKs",
        "Y3fPT-S45Us", "kebBJT8NVyM", "tBOWJwGYrIw", "-BPHzhfLeKk", "2EtPHCHoScU",
        "8BiLurrzFRw", "O1HvJUPMiVE",
    ],
    "Late Night & Dark Chill": [
        "FNXw3Ly0ncU", "WkXpvoyVz5E", "-A_r9MKHPLw", "ebisKeYmEFU", "AnAs45V8CEg",
        "UJI9fO2YArg", "Cl5Vkd4N03Q", "_cg8ILoaEgs", "Z14-ja7NMTw", "MSP-ZBKFCCM",
        "4XQ5Zu_8vGU", "02VlO-J4AqY", "83Syt2KpFFY", "-GXoYsUODok", "2LKJiANbmWA",
        "mOB1S1qXcPQ", "NIbTNLtcwWY", "3j3aOdJJSA0", "_NK9ffIGk6k", "LEPhR_bVIKg",
        "3nPSpwjlRbM", "DdI598gKkKw", "rOCe2i7fOCQ", "MWv0HqPwMs4", "HfyiddzZhq8",
        "bZsL5v_zH-o", "mBYntOhxJ4s", "VyDqOPjjkOI", "8prW4FU0bpw", "CM2nLRbms-s",
        "ykERRIOSOD8", "lSfKDM85NiA", "sFGgULop490", "WrgxnqOIPRc", "daLyk_96mnc",
        "x9EoXWJ_cWM", "WSy0sjZiO8I", "BgtP5hoEomo", "LlxOzikJ0a4", "mtHJvyGasS4",
        "eVRbaYq5Aw4", "_qBpfj3_FKM", "LW_3Q_-8oP0", "CCMWfWa3yv0", "uOQG38DriDM",
        "NbSZXzOg1Q4", "cOEYDY2ccb8", "DnTAVIRASEQ", "xLYQAbVKthM", "MjhkHeqOUag",
        "KQ5qkE584IU", "Y4u93l61MtU", "BLFGsxijRHg",
    ],
    "Acoustic, Classical & Focus": [
        "2yJ4TWbb1xw", "WwFwk0K67q8", "8CeYNJ-s0Kw", "rExuR1Wcixw", "TPiIv_X1rKA",
        "B-1ZzOp0UUA", "Z9Onb_z0XPI", "Hcb03ww4NfM", "LOGzyy_KtaM", "7De4-ozHOQM",
        "g1K4Vyhmg9o", "elwjTpPHVl4", "LsWl031Qxe8", "cdp8ixOfutA", "yqZ03i6XTUQ",
        "DY-kuFjWXts", "oTo29t1gqmE", "7GtM_wCddCs", "Q3TI27IN7X0", "A10_nVd4GcI",
        "S-nDpseuXXo", "4JZ-o3iAJv4", "vp8tjpLAEfA", "rOWDEfnWx5s", "ieTg2ZL4_H8",
        "__mKFcldYag", "2FLZxskTVtc", "W91-jAQ2ijM", "G2nCAyP3xBI", "voAB-t44fGA",
        "X4Ge5bWV1jY", "j-vbmjDd2gY", "FUW5jcV06AU", "2Py-vVdF0is", "LqJVWSWggdc",
        "_jD3StoA_So", "637yIhL1juU", "qykkSOmsrBQ", "hIrCXeuYaWs", "Foz4T7MQmAw",
        "IEs1_3vRIFc", "wkdheX5CaDA", "nqoMgCK6wKY", "kdKkcLbu4WU", "u2LnysUx55I",
        "qwJaMoqisc8",
    ],
}


def add_tracks_safely(yt: YTMusic, playlist_id: str, video_ids: list[str]) -> tuple[int, list[str]]:
    unique_ids = list(dict.fromkeys(video_ids))
    added = 0
    failed = []

    for i in range(0, len(unique_ids), BATCH_SIZE):
        chunk = unique_ids[i : i + BATCH_SIZE]
        try:
            yt.add_playlist_items(playlist_id, chunk, duplicates=False)
            added += len(chunk)
        except Exception:
            # Fallback: add one-by-one if a single unavailable video broke the chunk
            for vid in chunk:
                try:
                    yt.add_playlist_items(playlist_id, [vid], duplicates=False)
                    added += 1
                    time.sleep(0.3)
                except Exception:
                    failed.append(vid)
        time.sleep(1.5)

    return added, failed


def main():
    yt = YTMusic("browser.json")
    existing = {}

    if SKIP_EXISTING_PLAYLISTS:
        for pl in yt.get_library_playlists(limit=100):
            existing[pl["title"].strip().lower()] = pl["playlistId"]

    total_added = 0
    all_failed = {}

    for name, ids in PLAYLISTS.items():
        if SKIP_EXISTING_PLAYLISTS and name.lower() in existing:
            print(f"[SKIP] '{name}' already exists (ID: {existing[name.lower()]})")
            continue

        print(f"Creating '{name}' ({len(ids)} tracks)...")
        playlist_id = yt.create_playlist(
            title=name,
            description=f"Sorted Liked Music — {name}",
            privacy_status=PRIVACY_STATUS,
        )
        added, failed = add_tracks_safely(yt, playlist_id, ids)
        total_added += added
        if failed:
            all_failed[name] = failed
        print(f"  -> Done: {added}/{len(ids)} added | {len(failed)} skipped")
        time.sleep(2)

    print(f"\nAll finished! Total tracks added: {total_added}")
    if all_failed:
        print("Unavailable/skipped video IDs:")
        for pl_name, vids in all_failed.items():
            print(f"  {pl_name}: {vids}")


if __name__ == "__main__":
    main()