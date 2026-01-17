'''
@Description: 
@Author: QiLan Gao
@Date: 2025-09-05 10:46:47
@LastEditTime: 2025-09-28 16:38:36
@LastEditors: QiLan Gao
'''
# -*- coding: utf-8 -*-
import numpy as np

def maxwell_relaxation_time(eta, mu_gpa, year_seconds=365*24*3600):
    """
    计算 Maxwell 松弛时间
    参数:
        eta : float 粘度 (Pa·s)
        mu_gpa : float 剪切模量 (GPa)
        year_seconds : 一年的秒数 (默认365天=31536000)
    返回:
        tau_sec  : 松弛时间 (秒)
        tau_year : 松弛时间 (年)
    """
    mu = mu_gpa * 1e9  # GPa -> Pa
    tau_sec = eta / mu
    tau_year = tau_sec / year_seconds
    return tau_sec, tau_year


# 示例：上地幔 μ = 68.646 GPa，η = 1e20 Pa·s
mu_gpa = 46   # GPa
eta = 1e23        # Pa·s
 
tau_sec, tau_year = maxwell_relaxation_time(eta, mu_gpa)

print(f"μ = {mu_gpa:.3f} GPa, η = {eta:.1e} Pa·s")
print(f"Maxwell 松弛时间: {tau_sec:.3e} s ≈ {tau_year*10:.2f} 年")
