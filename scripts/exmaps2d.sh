#!/bin/sh
# Program Name: maps2d
# Author(s)/Contact(s): Mallory Row
# Abstract: Create plots for mean error comparisons
#           between model-to-model and model to observations
# History Log:
#   02/2020: Initial version of script
#
# Usage:
#   Parameters:
#       agrument to script
#   Input Files:
#       file
#   Output Files:
#       file
#
# Condition codes:
#       0 - Normal exit
#
# User controllable options: None

set -x

export RUN_abbrev="$RUN"

# Set up directories
mkdir -p $RUN
cd $RUN

# WCOSS2: Remove cray-mpich, proj if loaded
if [ $machine = "WCOSS2" ]; then
    if [[ "$_LMFILES_" == *"/cray-mpich/"* ]]; then
        module unload cray-mpich
    fi
fi

# Check user's configuration file
python $USHverif_global/check_config.py
status=$?
[[ $status -ne 0 ]] && exit $status
[[ $status -eq 0 ]] && echo "Succesfully ran check_config.py"
echo

# Set up environment variables for initialization, valid, and forecast hours and source them
python $USHverif_global/set_init_valid_fhr_info.py
status=$?
[[ $status -ne 0 ]] && exit $status
[[ $status -eq 0 ]] && echo "Succesfully ran set_init_valid_fhr_info.py"
echo
. $DATA/$RUN/python_gen_env_vars.sh
status=$?
[[ $status -ne 0 ]] && exit $status
[[ $status -eq 0 ]] && echo "Succesfully sourced python_gen_env_vars.sh"
echo

# Link needed data files and set up model information
mkdir -p data
python $USHverif_global/get_data_files.py
status=$?
[[ $status -ne 0 ]] && exit $status
[[ $status -eq 0 ]] && echo "Succesfully ran get_data_files.py"
echo

# Create output directories
python $USHverif_global/create_output_dirs.py
status=$?
[[ $status -ne 0 ]] && exit $status
[[ $status -eq 0 ]] && echo "Succesfully ran create_output_dirs.py"
echo

# Create job scripts to run
python $USHverif_global/create_job_scripts.py
status=$?
[[ $status -ne 0 ]] && exit $status
[[ $status -eq 0 ]] && echo "Succesfully ran create_job_scripts.py"

# Run METplus job scripts
chmod u+x metplus_job_scripts/job*
ncount_poe=$(ls -l  metplus_job_scripts/poe* |wc -l)
ncount_job=$(ls -l  metplus_job_scripts/job* |wc -l)
if [ $MPMD = YES ]; then
    nc=0
    while [ $nc -lt $ncount_poe ]; do
        nc=$((nc+1))
        poe_script=$DATA/$RUN/metplus_job_scripts/poe_jobs${nc}
        chmod 775 $poe_script
        export MP_PGMMODEL=mpmd
        export MP_CMDFILE=${poe_script}
        if [ $machine = WCOSS2 ]; then
            export LD_LIBRARY_PATH=/apps/dev/pmi-fix:$LD_LIBRARY_PATH
            launcher="mpiexec -np ${nproc} -ppn ${ncpus_per_node} --cpu-bind verbose,depth cfp"
        elif [ $machine = GAEAC6 ]; then
            NTASKS=$(grep -cve '^\s*$\|^\s*#' $poe_script)
            launcher="srun --mpi=none -n $NTASKS --export=ALL --multi-prog --kill-on-bad-exit=0"
        else
            launcher="srun --export=ALL --multi-prog --kill-on-bad-exit=0"
        fi
        $launcher $MP_CMDFILE
    done
else
    nc=0
    while [ $nc -lt $ncount_job ]; do
        nc=$((nc+1))
        sh +x $DATA/$RUN/metplus_job_scripts/job${nc}
    done
fi

# Run special calculated variables for model2obs
if [ $machine != "ORION" ]; then
    python $USHverif_global/plots/maps2d/plot_maps2d_model2obs_calc_vars_lat_lon_errors.py
fi

# Tar up plots
python $USHverif_global/plots/tar_images.py
status=$?
[[ $status -ne 0 ]] && exit $status
[[ $status -eq 0 ]] && echo "Successfully ran tar_images.py"

# Send images to web
if [ $SEND2WEB = YES ] ; then
    python $USHverif_global/build_webpage.py
    status=$?
    [[ $status -ne 0 ]] && exit $status
    [[ $status -eq 0 ]] && echo "Succesfully ran build_webpage.py"
    echo
fi
