'''
Program Name: step2_grid2obs_create_job_scripts.py
Contact(s): Shannon Shields
Abstract: This script is run by exgrid2obs_step2.sh in scripts/.
          This creates multiple independent job cards. These
          jobs contain all the necessary environment variables
          and commands needed to run the specific
          plot verification use case and types (each job
          could be run independently on the command line).
'''

import sys
import os
import datetime
import glob
import itertools
import numpy as np
import subprocess
import copy
import verif_global_util as vfg_util

print("BEGIN: "+os.path.basename(__file__))

# Read in environment variables
DATA = os.environ['DATA']
RUN = os.environ['RUN']
RUN_CASE = (RUN.split('_')[0])
JOB_GROUP = os.environ['JOB_GROUP']
machine = os.environ['machine']
MPMD = os.environ['MPMD']
ncpus_per_node = int(os.environ['ncpus_per_node'])
start_date = os.environ['start_date']
end_date = os.environ['end_date']
plot_by = os.environ['plot_by']
RUN_abbrev = os.environ['RUN_abbrev']
case_type_list = os.environ[RUN_abbrev+'_type_list'].split(' ')
met_ver = os.environ['MET_version']
MET_ROOT = os.environ['HOMEMET']
use_preset_yaxis = os.environ["g2o2_use_preset_yaxis"]

njobs = 0
JOB_GROUP_jobs_dir = os.path.join(DATA, RUN,
                                  'plot_job_scripts', JOB_GROUP)
vfg_util.make_dir(JOB_GROUP_jobs_dir)

# Set up base plotting information dictionary
base_plot_jobs_info_dict = {
    'grid2obs_upper_air': {
        'TMP': {'vx_masks': ['G003','NH', 'SH', 'TRO', 'G236', 'POLAR','ARCTIC'],
                 'fcst_var_dict': {'name': 'TMP',
                                   'levels': ['P1000', 'P925', 'P850',
                                               'P700', 'P500', 'P400',
                                               'P300', 'P250', 'P200',
                                               'P150', 'P100', 'P50',
                                               'P20', 'P10', 'P5', 'P1']},
                 'obs_var_dict': {'name': 'TMP',
                                  'levels': ['P1000', 'P925', 'P850',
                                                'P700', 'P500', 'P400',
                                                'P300', 'P250', 'P200',
                                                'P150', 'P100', 'P50',
                                                'P20', 'P10', 'P5', 'P1']},
                 'obs_name': 'ADPUPA'},
        'RH': {'vx_masks': ['G003','NH', 'SH', 'TRO', 'G236', 'POLAR','ARCTIC'],
                   'fcst_var_dict': {'name': 'RH',
                                     'levels':['P1000', 'P925', 'P850',
                                                'P700', 'P500', 'P400',
                                                'P300', 'P250', 'P200',
                                                'P150', 'P100', 'P50',
                                                'P20', 'P10', 'P5', 'P1']},
                   'obs_var_dict': {'name': 'RH',
                                    'levels': ['P1000', 'P925', 'P850',
                                                'P700', 'P500', 'P400',
                                                'P300', 'P250', 'P200',
                                                'P150', 'P100', 'P50',
                                                'P20', 'P10', 'P5', 'P1']},
                   'obs_name': 'ADPUPA'},
        'SPFH': {'vx_masks': ['G003','NH', 'SH', 'TRO', 'G236', 'POLAR','ARCTIC'],
                    'fcst_var_dict': {'name': 'SPFH',
                                      'levels': ['P1000', 'P925', 'P850',
                                                  'P700', 'P500', 'P400',
                                                  'P300', 'P250', 'P200',
                                                  'P150', 'P100', 'P50',
                                                  'P20', 'P10', 'P5', 'P1']},
                    'obs_var_dict': {'name': 'SPFH',
                                     'levels':['P1000', 'P925', 'P850',
                                                'P700', 'P500', 'P400',
                                                'P300', 'P250', 'P200',
                                                'P150', 'P100', 'P50',
                                                'P20', 'P10', 'P5', 'P1']},
                    'obs_name': 'ADPUPA'},

        'HGT': {'vx_masks': ['G003','NH', 'SH', 'TRO', 'G236', 'POLAR','ARCTIC'],
                      'fcst_var_dict': {'name': 'HGT',
                                        'levels': ['P1000', 'P925', 'P850',
                                                   'P700', 'P500', 'P400',
                                                   'P300', 'P250', 'P200',
                                                   'P150', 'P100', 'P50',
                                                   'P20', 'P10', 'P5', 'P1']},
                      'obs_var_dict': {'name': 'HGT',
                                       'levels': ['P1000', 'P925', 'P850',
                                                   'P700', 'P500', 'P400',
                                                   'P300', 'P250', 'P200',
                                                   'P150', 'P100', 'P50',
                                                   'P20', 'P10', 'P5', 'P1']},
                   'obs_name': 'ADPUPA'},
        'UGRD_VGRD': {'vx_masks': ['G003','NH', 'SH', 'TRO', 'G236', 'POLAR','ARCTIC'],
                       'fcst_var_dict': {'name': 'UGRD_VGRD',
                                         'levels': ['P1000', 'P925', 'P850',
                                                   'P700', 'P500', 'P400',
                                                   'P300', 'P250', 'P200',
                                                   'P150', 'P100', 'P50',
                                                   'P20', 'P10', 'P5', 'P1']},
                       'obs_var_dict': {'name': 'UGRD_VGRD',
                                        'levels':  ['P1000', 'P925', 'P850',
                                                   'P700', 'P500', 'P400',
                                                   'P300', 'P250', 'P200',
                                                   'P150', 'P100', 'P50',
                                                   'P20', 'P10', 'P5', 'P1']},
                       'obs_name': 'ADPUPA'}        
    },
    'grid2obs_conus_sfc': {
        'TMP2m': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                               'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                               'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'],
                   'fcst_var_dict': {'name': 'TMP',
                                     'levels': ['Z2']},
                   'obs_var_dict': {'name': 'TMP',
                                    'levels': ['Z2']},
                   'obs_name': 'ADPSFC'},            
        'RH2m': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                               'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                               'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'], 
                     'fcst_var_dict': {'name': 'RH',
                                       'levels': ['Z2']},
                     'obs_var_dict': {'name': 'RH',
                                      'levels': ['Z2']},
                     'obs_name': 'ADPSFC'},
        'DPT2m': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                               'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                               'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'], 
                       'fcst_var_dict': {'name': 'DPT',
                                         'levels': ['Z2']},
                       'obs_var_dict': {'name': 'DPT',
                                        'levels': ['Z2']},
                       'obs_name': 'ADPSFC'},            
        'TCDC': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                               'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                               'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'],
                          'fcst_var_dict': {'name': 'TCDC',
                                            'levels': ['TOTAL']},
                          'obs_var_dict': {'name': 'TCDC',
                                           'levels': ['TOTAL']},
                          'obs_name': 'ADPSFC'},

        'PRMSL': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                               'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                               'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'],
                         'fcst_var_dict': {'name': 'PRMSL',
                                           'levels': ['Z0']},
                         'obs_var_dict': {'name': 'PRMSL',
                                          'levels': ['Z0']},
                         'obs_name': 'ADPSFC'},
        'VISsfc': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                                    'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                                    'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'],
                       'fcst_var_dict': {'name': 'VIS',
                                         'levels': ['Z0']},
                       'obs_var_dict': {'name': 'VIS',
                                        'levels': ['Z0']},
                       'obs_name': 'ADPSFC'},        
        'CAPEsfc': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                                    'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                                    'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'],
                         'fcst_var_dict': {'name': 'CAPE',
                                           'levels': ['Z0']},
                         'obs_var_dict': {'name': 'CAPE',
                                          'levels': ['L100000-0']}, 
                         'obs_name': 'ADPUPA'},
        'HGTcldceil': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                                    'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                                    'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'],
                            'fcst_var_dict': {'name': 'HGT',
                                      'levels': ['L0']},
                             'obs_var_dict': {'name': 'HGT',
                                     'levels': ['L0']},
                             'obs_name': 'ADPSFC'},
        'HPBL': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                              'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                              'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'],
                      'fcst_var_dict': {'name': 'HPBL',
                                        'levels': ['L0']},
                      'obs_var_dict': {'name': 'HPBL',
                                       'levels': ['L0']},
                      'obs_name': 'ADPUPA'},
        'GUSTsfc': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                                 'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                                 'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'],
                     'fcst_var_dict': {'name': 'GUST',
                                       'levels': ['Z0']},
                     'obs_var_dict': {'name': 'GUST',
                                      'levels': ['Z0']},
                     'obs_name': 'ADPSFC'},        
        'UGRD_VGRD10m': {'vx_masks': ['G104','WEST', 'EAST', 'MDW', 'NPL', 'SPL', 'NEC',
                                      'SEC', 'NWC', 'SWC', 'NMT', 'SMT', 'SWD',
                                      'GRB', 'LMV', 'GMC', 'APL', 'NAK', 'SAK'],
                     'fcst_var_dict': {'name': 'UGRD_VGRD',
                                       'levels': ['Z10']},
                     'obs_var_dict': {'name': 'UGRD_VGRD',
                                      'levels': ['Z10']},
                     'obs_name': 'ADPSFC'}
    },
    'grid2obs_polar_sfc': {
        'TMP2m': {'vx_masks': ['ARCTIC'],
                   'fcst_var_dict': {'name': 'TMP',
                                     'levels': ['Z2']},
                   'obs_var_dict': {'name': 'TMP',
                                    'levels': ['Z2']},
                   'obs_name': 'IABP'},
        'TMPsfc': {'vx_masks': ['ARCTIC'],
                   'fcst_var_dict': {'name': 'TMP',
                                     'levels': ['Z0']},
                   'obs_var_dict': {'name': 'TMP',
                                    'levels': ['Z0']},
                   'obs_name': 'IABP'},        
        'PRESsfc': {'vx_masks': ['ARCTIC'],
                   'fcst_var_dict': {'name': 'PRES',
                                     'levels': ['Z0']},
                   'obs_var_dict': {'name': 'PRES',
                                    'levels': ['Z0']},
                   'obs_name': 'IABP'}        
    }
}

# condense_stats jobs
condense_stats_jobs_dict = copy.deepcopy(base_plot_jobs_info_dict)
#### pres_levs
for pres_levs_job in list(condense_stats_jobs_dict['grid2obs_upper_air'].keys()):
    if pres_levs_job == 'UGRD_VGRD':
        pres_levs_job_line_types = ['VL1L2']
    else:
        pres_levs_job_line_types = ['SL1L2']
    condense_stats_jobs_dict['grid2obs_upper_air'][pres_levs_job]['line_types'] = (
        pres_levs_job_line_types
    )
#### conus_sfc
for sfc_job in list(condense_stats_jobs_dict['grid2obs_conus_sfc'].keys()):
    if sfc_job == 'UGRD_VGRD10m':
        sfc_job_line_types = ['VL1L2']
    else:
        sfc_job_line_types = ['SL1L2']
    condense_stats_jobs_dict['grid2obs_conus_sfc'][sfc_job]['line_types'] = sfc_job_line_types
if JOB_GROUP == 'condense_stats':
    JOB_GROUP_dict = condense_stats_jobs_dict
#### polar_sfc
for psfc_job in list(condense_stats_jobs_dict['grid2obs_polar_sfc'].keys()):
    condense_stats_jobs_dict['grid2obs_polar_sfc'][psfc_job]['line_types'] = ['SL1L2']
if JOB_GROUP == 'condense_stats':
    JOB_GROUP_dict = condense_stats_jobs_dict

# filter_stats jobs
filter_stats_jobs_dict = copy.deepcopy(condense_stats_jobs_dict)
#### upper_air
for pres_levs_job in list(filter_stats_jobs_dict['grid2obs_upper_air'].keys()):
    (filter_stats_jobs_dict['grid2obs_upper_air'][pres_levs_job]\
     ['fcst_var_dict']['threshs']) = ['NA']
    (filter_stats_jobs_dict['grid2obs_upper_air'][pres_levs_job]\
     ['obs_var_dict']['threshs']) = ['NA']
    filter_stats_jobs_dict['grid2obs_upper_air'][pres_levs_job]['interps'] = [
        'BILIN/4'
    ]
#### conus_sfc
for sfc_job in list(filter_stats_jobs_dict['grid2obs_conus_sfc'].keys()):
    filter_stats_jobs_dict['grid2obs_conus_sfc'][sfc_job]['interps'] = ['BILIN/4']
    if 'CAPEsfc' in sfc_job:
        sfc_job_fcst_threshs = ['gt0||']
        sfc_job_obs_threshs = ['gt0']
    else:
        sfc_job_fcst_threshs = ['NA']
        sfc_job_obs_threshs = ['NA']
    filter_stats_jobs_dict['grid2obs_conus_sfc'][sfc_job]['fcst_var_dict']['threshs'] = (
        sfc_job_fcst_threshs
        )
    filter_stats_jobs_dict['grid2obs_conus_sfc'][sfc_job]['obs_var_dict']['threshs'] = (
        sfc_job_obs_threshs
    )
#### polar_sfc
for psfc_job in list(filter_stats_jobs_dict['grid2obs_polar_sfc'].keys()):
    (filter_stats_jobs_dict['grid2obs_polar_sfc'][psfc_job]\
     ['fcst_var_dict']['threshs']) = ['NA']
    (filter_stats_jobs_dict['grid2obs_polar_sfc'][psfc_job]\
     ['obs_var_dict']['threshs']) = ['NA']
    filter_stats_jobs_dict['grid2obs_polar_sfc'][psfc_job]['interps'] = [
        'BILIN/4'
    ] 
if JOB_GROUP == 'filter_stats':
    JOB_GROUP_dict = filter_stats_jobs_dict

# make_plots jobs
make_plots_jobs_dict = copy.deepcopy(filter_stats_jobs_dict)
# upper_air
pres_levs_stats = os.environ["g2o2_upper_air_stats_list"].split(' ')
if "fbar_obar" in pres_levs_stats:
    pres_levs_stats.remove("fbar_obar")
for pres_levs_job in list(make_plots_jobs_dict['grid2obs_upper_air'].keys()):
    del make_plots_jobs_dict['grid2obs_upper_air'][pres_levs_job]['line_types']
    if pres_levs_job == 'UGRD_VGRD':
        pres_levs_job_line_type = 'VL1L2'
    else:
        pres_levs_job_line_type = 'SL1L2'
    make_plots_jobs_dict['grid2obs_upper_air'][pres_levs_job]['line_type_stats'] = [
        f"{pres_levs_job_line_type}/{s.upper()}" \
        for s in pres_levs_stats
    ]
    make_plots_jobs_dict['grid2obs_upper_air'][pres_levs_job]['plots'] =[
        'time_series', 'lead_average','stat_by_level', 'lead_by_level'
    ]
    if pres_levs_job_line_type == "SL1L2" and \
            "fbar_obar" in os.environ["g2o2_upper_air_stats_list"]:
        make_plots_jobs_dict['grid2obs_upper_air'][pres_levs_job+'_FBAR_OBAR'] = copy.deepcopy(
            make_plots_jobs_dict['grid2obs_upper_air'][pres_levs_job]
        )
        make_plots_jobs_dict['grid2obs_upper_air'][pres_levs_job+'_FBAR_OBAR']['line_type_stats']=[
            'SL1L2/FBAR_OBAR'
        ]
        make_plots_jobs_dict['grid2obs_upper_air'][pres_levs_job+'_FBAR_OBAR']['plots'] = [
            'time_series'
        ]
# conus_sfc
sfc_stats = os.environ["g2o2_conus_sfc_stats_list"].split(' ')
if "fbar_obar" in sfc_stats:
    sfc_stats.remove("fbar_obar")
for sfc_job in list(make_plots_jobs_dict['grid2obs_conus_sfc'].keys()):
    del make_plots_jobs_dict['grid2obs_conus_sfc'][sfc_job]['line_types']
    if sfc_job == 'UGRD_VGRD10m':
        sfc_job_line_type = 'VL1L2'
    else:
        sfc_job_line_type = 'SL1L2'
    make_plots_jobs_dict['grid2obs_conus_sfc'][sfc_job]['line_type_stats'] = [
        f"{sfc_job_line_type}/{s.upper()}" \
        for s in sfc_stats
    ]
    make_plots_jobs_dict['grid2obs_conus_sfc'][sfc_job]['plots'] = [
        'time_series','lead_average'
    ]
    if sfc_job_line_type == "SL1L2" and \
            "fbar_obar" in os.environ["g2o2_conus_sfc_stats_list"]:
        make_plots_jobs_dict['grid2obs_conus_sfc'][sfc_job+'_FBAR_OBAR'] = copy.deepcopy(
            make_plots_jobs_dict['grid2obs_conus_sfc'][sfc_job]
        )
        make_plots_jobs_dict['grid2obs_conus_sfc'][sfc_job+'_FBAR_OBAR']['line_type_stats']=[
            'SL1L2/FBAR_OBAR'
        ]
        make_plots_jobs_dict['grid2obs_conus_sfc'][sfc_job+'_FBAR_OBAR']['plots'] = [
            'time_series'
        ]
#### polar_sfc
psfc_stats = os.environ["g2o2_polar_sfc_stats_list"].split(' ')
if "fbar_obar" in psfc_stats:
    psfc_stats.remove("fbar_obar")
for psfc_job in list(make_plots_jobs_dict['grid2obs_polar_sfc'].keys()):
    del make_plots_jobs_dict['grid2obs_polar_sfc'][psfc_job]['line_types']
    make_plots_jobs_dict['grid2obs_polar_sfc'][psfc_job]['line_type_stats'] = [
        f"SL1L2/{s.upper()}" \
        for s in psfc_stats
    ]
    make_plots_jobs_dict['grid2obs_polar_sfc'][psfc_job]['plots'] = [
        'time_series','lead_average'
    ]
    if "fbar_obar" in os.environ["g2o2_polar_sfc_stats_list"]:
        make_plots_jobs_dict['grid2obs_polar_sfc'][psfc_job+'_FBAR_OBAR'] = copy.deepcopy(
            make_plots_jobs_dict['grid2obs_polar_sfc'][psfc_job]
        )
        make_plots_jobs_dict['grid2obs_polar_sfc'][psfc_job+'_FBAR_OBAR']['line_type_stats']=[
           'SL1L2/FBAR_OBAR'
        ]
        make_plots_jobs_dict['grid2obs_polar_sfc'][psfc_job+'_FBAR_OBAR']['plots'] = [
            'time_series'
        ]
if JOB_GROUP == 'make_plots':
    JOB_GROUP_dict = make_plots_jobs_dict

# Set up model environment variables in dictionary
model_list = os.environ['model_list'].split(' ')
for case_type in case_type_list:
    print("----> Making job scripts for "+RUN+" "
          +case_type+" for job group "+JOB_GROUP)
    RUN_abbrev_type = RUN_abbrev+'_'+case_type
    model_plot_name_list = (
        os.environ[RUN_abbrev+'_model_plot_name_list'].split(' ')
    )
    case_type_plot_jobs_dict = JOB_GROUP_dict[f"grid2obs_{case_type}"]
    for case_type_job in list(case_type_plot_jobs_dict.keys()):
        # Initialize job environment dictionary
        job_env_dict = vfg_util.initialize_job_env_dict(
            case_type, JOB_GROUP,
            RUN_abbrev_type, case_type_job
        )
        job_env_dict['RUN_CASE'] = RUN_CASE
        job_env_dict['start_date'] = start_date
        job_env_dict['end_date'] = end_date
        job_env_dict['plot_by'] = plot_by
        case_type_env_list = ['grid', 'event_eq']
        for case_type_env in case_type_env_list:
            job_env_dict[case_type_env] = (
                os.environ[RUN_abbrev_type+'_'+case_type_env]
            )
        if JOB_GROUP in ['filter_stats', 'make_plots']:
            valid_hr_start = int(job_env_dict['valid_hr_start'])
            valid_hr_end = int(job_env_dict['valid_hr_end'])
            valid_hr_inc = int(job_env_dict['valid_hr_inc'])
            valid_hrs = list(range(valid_hr_start,
                                   valid_hr_end+valid_hr_inc,
                                   valid_hr_inc))
        obs_list = (
            os.environ[RUN_abbrev_type+'_msg_type_list']\
            .split(' ')
        )
        for data_name in ['fcst', 'obs']:
            job_env_dict[data_name+'_var_name'] =  (
                case_type_plot_jobs_dict[case_type_job]\
                [data_name+'_var_dict']['name']
            )
        if JOB_GROUP == 'condense_stats':
            JOB_GROUP_case_type_job_product_loops = list(itertools.product(
                case_type_plot_jobs_dict[case_type_job]['line_types'],
                case_type_plot_jobs_dict[case_type_job]['fcst_var_dict']['levels'],
                case_type_plot_jobs_dict[case_type_job]['vx_masks'],
                model_list
            ))
        elif JOB_GROUP == 'filter_stats':
            JOB_GROUP_case_type_job_product_loops = list(itertools.product(
                case_type_plot_jobs_dict[case_type_job]['line_types'],
                case_type_plot_jobs_dict[case_type_job]['fcst_var_dict']['levels'],
                case_type_plot_jobs_dict[case_type_job]['vx_masks'],
                model_list,
                case_type_plot_jobs_dict[case_type_job]['fcst_var_dict']['threshs'],
                case_type_plot_jobs_dict[case_type_job]['interps'],
                valid_hrs
            ))
        elif JOB_GROUP == 'make_plots':
            JOB_GROUP_case_type_job_product_loops = list(itertools.product(
                case_type_plot_jobs_dict[case_type_job]['line_type_stats'],
                case_type_plot_jobs_dict[case_type_job]['plots'],
                case_type_plot_jobs_dict[case_type_job]['vx_masks'],
                case_type_plot_jobs_dict[case_type_job]['interps']
            ))
            ts_preset_yaxis_df = vfg_util.read_preset_yaxis_file(
                use_preset_yaxis,
                os.path.join(os.environ['USHverif_global'], 'plots',
                             'grid2obs', 'time_series_preset_yaxis.txt')
            )
        for loop_info in JOB_GROUP_case_type_job_product_loops:
            if JOB_GROUP in ['condense_stats', 'filter_stats']:
                job_env_dict['fcst_var_level'] = loop_info[1]
                job_env_dict['obs_var_level'] = (
                    case_type_plot_jobs_dict[case_type_job]\
                    ['obs_var_dict']['levels'][
                        case_type_plot_jobs_dict[case_type_job]\
                        ['fcst_var_dict']['levels'].index(loop_info[1])
                    ]
                )
                job_env_dict['model_list'] = loop_info[3]
                job_env_dict['model_plot_name_list'] = (
                    model_plot_name_list[model_list.index(loop_info[3])]
                )
                if case_type_plot_jobs_dict[case_type_job]\
                        ['fcst_var_dict']['name'] in ("HPBL", "CAPE"):
                    job_env_dict['obs_list'] = obs_list[1]
                else:
                    job_env_dict['obs_list'] = obs_list[0]
                job_env_dict['line_type'] = loop_info[0]
                job_env_dict['vx_mask'] = loop_info[2]
                if JOB_GROUP == 'filter_stats':
                    job_env_dict['fcst_var_thresh'] = loop_info[4]
                    job_env_dict['obs_var_thresh'] = (
                        case_type_plot_jobs_dict[case_type_job]\
                        ['obs_var_dict']['threshs'][
                            case_type_plot_jobs_dict[case_type_job]\
                            ['fcst_var_dict']['threshs'].index(loop_info[4])
                        ]
                    )
                    job_env_dict['interp_method'] = loop_info[5].split('/')[0]
                    job_env_dict['interp_points'] = loop_info[5].split('/')[1]
                # Set up output directories
                njobs+=1
                job_env_dict['job_id'] = 'job'+str(njobs)
                job_DATA_dir = os.path.join(DATA, RUN, 'plot_output',
                                            'plot_by_'+plot_by,
                                            JOB_GROUP, case_type)
                job_env_dict['job_DATA_dir'] = job_DATA_dir
                vfg_util.make_dir(job_env_dict['job_DATA_dir'])
                # Create job file
                job_file = os.path.join(JOB_GROUP_jobs_dir,
                                        'job'+str(njobs))
                print("Creating job script: "+job_file)
                job = open(job_file, 'w')
                job.write('#!/bin/bash\n')
                job.write('set -x\n')
                job.write('\n')
                # Write environment variables
                for name, value in job_env_dict.items():
                    job.write('export '+name+'="'+value+'"\n')
                job.write('\n')
                job.write(
                    vfg_util.python_command('grid2obs', 'grid2obs_plots.py',[])
                    +'\n'
                )
                job.close()
            elif JOB_GROUP == 'make_plots':
                job_env_dict['model_list'] = ', '.join(model_list)
                job_env_dict['model_plot_name_list'] = (
                    ', '.join(model_plot_name_list)
                )
                if case_type_plot_jobs_dict[case_type_job]\
                        ['fcst_var_dict']['name'] in ("HPBL", "CAPE"):
                    job_env_dict['obs_list'] = obs_list[1]
                else:
                    job_env_dict['obs_list'] = obs_list[0]
                job_env_dict['line_type'] = loop_info[0].split('/')[0]
                job_env_dict['stat'] = loop_info[0].split('/')[1]
                job_env_dict['plot'] = loop_info[1]
                job_env_dict['vx_mask'] = loop_info[2]
                job_env_dict['interp_method'] = loop_info[3].split('/')[0]
                job_env_dict['interp_points'] = loop_info[3].split('/')[1]
                if job_env_dict['plot'] == 'time_series':
                    check_combo = f"{job_env_dict['fcst_var_name']}_{job_env_dict['stat']}"
                    var_name_stat_settings = ts_preset_yaxis_df.query("VAR_STAT == @check_combo")
                    if not var_name_stat_settings.empty:
                        job_env_dict['use_preset_yaxis'] = 'YES'
                        job_env_dict['yaxis_min'] = str(var_name_stat_settings['MIN'].iloc[0])
                        job_env_dict['yaxis_max'] = str(var_name_stat_settings['MAX'].iloc[0])
                        job_env_dict['yaxis_inc'] = str(var_name_stat_settings['INC'].iloc[0])
                    else:
                        job_env_dict['use_preset_yaxis'] = 'NO'
                        job_env_dict['yaxis_min'] = 'NA'
                        job_env_dict['yaxis_max'] = 'NA'
                        job_env_dict['yaxis_inc'] = 'NA'
                else:
                    for check_key in ['use_preset_yaxis', 'yaxis_min',
                                      'yaxis_max', 'yaxis_inc']:
                        job_env_dict.pop(check_key, None)
                if job_env_dict['plot'] == 'valid_hour_average':
                    plot_valid_hrs_loop = [valid_hrs]
                else:
                    plot_valid_hrs_loop = valid_hrs
                if job_env_dict['plot'] in ['threshold_average',
                                            'performance_diagram']:
                    plot_fcst_threshs_loop = [
                        case_type_plot_jobs_dict[case_type_job]\
                        ['fcst_var_dict']['threshs']
                    ]

                else:
                    plot_fcst_threshs_loop = (
                        case_type_plot_jobs_dict[case_type_job]\
                        ['fcst_var_dict']['threshs']
                    )
                if job_env_dict['plot'] in ['stat_by_level', 'lead_by_level',
                                            'date_by_level']:
                    if case_type_plot_jobs_dict[case_type_job]\
                            ['fcst_var_dict']['name'] == 'O3MR':
                        plot_fcst_levels_loop = ['all']
                    else:
                        plot_fcst_levels_loop = ['all', 'trop', 'strat',
                                                 'ltrop', 'utrop']
                else:
                    plot_fcst_levels_loop = (
                        case_type_plot_jobs_dict[case_type_job]\
                        ['fcst_var_dict']['levels']
                    )
                for plot_loop_info in list(
                    itertools.product(plot_valid_hrs_loop,
                                      plot_fcst_threshs_loop,
                                      plot_fcst_levels_loop)
                ):
                    if job_env_dict['plot'] == 'valid_hour_average':
                        job_env_dict['valid_hr_start'] = str(
                            plot_loop_info[0][0]
                        ).zfill(2)
                        job_env_dict['valid_hr_end'] = str(
                            plot_loop_info[0][-1]
                        ).zfill(2)
                        job_env_dict['valid_hr_inc'] = str(valid_hr_inc)
                    else:
                        job_env_dict['valid_hr_start'] = str(
                            plot_loop_info[0]
                        ).zfill(2)
                        job_env_dict['valid_hr_end'] = str(
                            plot_loop_info[0]
                        ).zfill(2)
                        job_env_dict['valid_hr_inc'] = str(valid_hr_inc)
                    if job_env_dict['plot'] in ['threshold_average',
                                                'performance_diagram']:
                        job_env_dict['fcst_var_thresh_list'] = ', '.join(
                            plot_loop_info[1]
                        )
                        job_env_dict['obs_var_thresh_list'] = ', '.join(
                            case_type_plot_jobs_dict[case_type_job]\
                            ['obs_var_dict']['threshs']
                        )
                    else:
                        job_env_dict['fcst_var_thresh_list'] = (
                            plot_loop_info[1]
                        )
                        job_env_dict['obs_var_thresh_list'] = (
                            case_type_plot_jobs_dict[case_type_job]\
                            ['obs_var_dict']['threshs']\
                            [case_type_plot_jobs_dict[case_type_job]\
                             ['fcst_var_dict']['threshs']\
                             .index(plot_loop_info[1])]
                        )
                    if job_env_dict['plot'] in ['stat_by_level',
                                                'lead_by_level',
                                                'date_by_level']:
                        job_env_dict['vert_profile'] = plot_loop_info[2]
                        job_env_dict['fcst_var_level_list'] = ', '.join(
                            case_type_plot_jobs_dict[case_type_job]\
                            ['fcst_var_dict']['levels']
                        )
                        job_env_dict['obs_var_level_list'] = ', '.join(
                            case_type_plot_jobs_dict[case_type_job]\
                            ['obs_var_dict']['levels']
                        )
                    else:
                        if 'vert_profile' in job_env_dict:
                            job_env_dict.pop('vert_profile')
                        job_env_dict['fcst_var_level_list'] = plot_loop_info[2]
                        job_env_dict['obs_var_level_list'] = (
                            case_type_plot_jobs_dict[case_type_job]\
                            ['obs_var_dict']['levels']\
                            [case_type_plot_jobs_dict[case_type_job]\
                             ['fcst_var_dict']['levels']\
                             .index(plot_loop_info[2])]
                        )
                    run_verif_global_g2o_plots = ['plots']
                    for run_verif_global_g2o_plot in run_verif_global_g2o_plots:
                        # Set up output directories
                        njobs+=1
                        job_env_dict['job_id'] = 'job'+str(njobs)
                        job_DATA_dir = os.path.join(DATA, RUN, 'plot_output',
                                                    'plot_by_'+plot_by,
                                                    JOB_GROUP, case_type)
                        job_env_dict['job_DATA_dir'] = job_DATA_dir
                        vfg_util.make_dir(job_env_dict['job_DATA_dir'])
                        # Create job file
                        job_file = os.path.join(JOB_GROUP_jobs_dir,
                                                'job'+str(njobs))
                        print("Creating job script: "+job_file)
                        job = open(job_file, 'w')
                        job.write('#!/bin/bash\n')
                        job.write('set -x\n')
                        job.write('\n')
                        # Write environment variables
                        job_env_dict['job_id'] = 'job'+str(njobs)
                        for name, value in job_env_dict.items():
                            job.write('export '+name+'="'+value+'"\n')
                        job.write('\n')
                        job.write(
                            vfg_util.python_command('grid2obs', 'grid2obs_plots.py',[])
                            +'\n'
                        )
                        job.close()

# If running MPMD, create POE scripts
if MPMD == 'YES':
    job_files = glob.glob(os.path.join(JOB_GROUP_jobs_dir, 'job*'))
    njob_files = len(job_files)
    if njob_files == 0:
        print("NOTE: No job files created in "+JOB_GROUP_jobs_dir)
    poe_files = glob.glob(os.path.join(JOB_GROUP_jobs_dir, 'poe*'))
    npoe_files = len(poe_files)
    if npoe_files > 0:
        for poe_file in poe_files:
            os.remove(poe_file)
    njob, iproc, node = 1, 0, 1
    while njob <= njob_files:
        job = 'job'+str(njob)
        if machine in ['HERA', 'ORION', 'HERCULES', 'GAEAC6', 'URSA']:
            if iproc >= ncpus_per_node:
                poe_file.close()
                iproc = 0
                node+=1
        poe_filename = os.path.join(JOB_GROUP_jobs_dir,
                                    'poe_jobs'+str(node))
        if iproc == 0:
            poe_file = open(poe_filename, 'w')
        iproc+=1
        if machine in ['HERA', 'ORION', 'HERCULES', 'GAEAC6', 'URSA']:
            poe_file.write(
                str(iproc-1)+' '
                +os.path.join(JOB_GROUP_jobs_dir,job)+'\n'
            )
        else:
            poe_file.write(
                os.path.join(JOB_GROUP_jobs_dir, job)+'\n'
            )
        njob+=1
    poe_file.close()
    # If at final record and have not reached the
    # final processor then write echo's to
    # poe script for remaining processors
    poe_filename = os.path.join(JOB_GROUP_jobs_dir,
                                f"poe_jobs{str(node)}")
    poe_file = open(poe_filename, 'a')
    iproc+=1
    while iproc <= ncpus_per_node:
        if machine in ['HERA', 'ORION', 'HERCULES', 'URSA']:
            poe_file.write(
                str(iproc-1)+' /bin/echo '+str(iproc)+'\n'
            )
        elif machine == 'WCOSS2':
            poe_file.write(
                '/bin/echo '+str(iproc)+'\n'
            )
        iproc+=1
    poe_file.close()

print("END: "+os.path.basename(__file__))
