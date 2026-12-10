# Philadelphia Neurodevelopmental Cohort template

A T1-weighted MRI template of 120 youths of the Philadelphia Neurodevelopmental Cohort (PNC), built
with ANTs in October 2015 by the Brain Behavior Laboratory of the University of Pennsylvania
(PennBBL), with a brain mask, a dilated brain mask, a brain probability map, six tissue priors and a
2 mm copy of the brain. PennBBL publishes the scripts that built it in its GitHub repository
https://github.com/PennBBL/pncReproc2015Scripts (folder `template/`), and shipped the images with
its pipeline xcpEngine, in the folder `space/PNC` of its Docker image `pennbbl/xcpengine:1.0`
(https://hub.docker.com/r/pennbbl/xcpengine). No PennBBL page distributes the images as a dataset of
their own, with a version or a DOI. TemplateFlow's other template of school-age children and
adolescents, MNIPediatricAsym (4.5 to 18.5 years), is independent of it.

## Participants

The PNC is a collaboration between the Center for Applied Genomics of the Children's Hospital of
Philadelphia (CHOP) and PennBBL; its participants are youths aged 8 to 21 years "who consulted the
CHOP network and volunteered to participate in genomic studies of complex pediatric disorders"
(dbGaP study phs000607). 1,445 of them underwent multimodal neuroimaging at Penn (Satterthwaite et
al., 2014).

PennBBL chose the 120 participants of the template from its PNC data release of July 30, 2015
("Selecting Subjects for PNC Template", `template/selectTemplateSampleV2.Rmd`, October 10, 2015). It
removed scans that failed visual quality assurance and participants with health problems, divided
the rest into five age quintiles, and chose in each quintile 12 healthy participants (no
psychopathology or medication) and 12 who were not (any psychopathology, medication allowed),
matched for sex and race. The 120 are thus 60 female and 60 male, 60 healthy and 60 not, 60
Caucasian and 60 not; their mean age, as the selection report computes it, was 15.35 years for the
female participants and 15.36 for the male ones. The selection report does not give their age range.
Ciric et al. (2017) describe a sample of 120, "balanced across sex, race, and age bins"; Scott et al.
(2019) speak of 140 participants, a number that neither PennBBL's scripts nor its lists support.

`tpl-PNC_participants.tsv` lists the 120 by their PNC identifiers, the BBL id (`source_id`) and the
id of the scan averaged into the template (`scan_id`). PennBBL publishes them twice, as the image
list of its scripts (`template/imageList.txt`) and as xcpEngine's `PNC_sample.csv`, which hold the
same 120 pairs. Age and sex are `n/a`: the PNC shares them, with its scans, only with qualified
investigators, through dbGaP's controlled access (Satterthwaite et al., 2016).

All scans were acquired on a single 3 T Siemens TIM Trio at the Hospital of the University of
Pennsylvania, with a quadrature body coil for transmission and a 32-channel head coil for reception
(Satterthwaite et al., 2014, 2016; the description of the study in dbGaP says 12-channel). The
T1-weighted scans are MPRAGE: TR 1810 ms, TE 3.5 ms, TI 1100 ms, flip angle 9°, field of view
180 × 240 mm, matrix 192 × 256, 160 slices of 1 mm, GRAPPA factor 2, 3 min 28 s.

## Methods

PennBBL built the template with ANTs (Avants et al., 2011a), in these steps (`template/` of its
repository):

1. Two runs of `buildtemplateparallel.sh` on the T1-weighted images, the second starting from the
   template of the first.
2. A joint intensity fusion: the 120 images registered to the second template were each normalized
   to the range 0 to 1 and padded by 5 voxels, and `antsJointFusion` fused them onto the second
   template, padded likewise. The result is the template, whose grid is that of the MPRAGE scans
   padded by 5 voxels on each side (202 × 266 × 170 voxels of 0.9375 × 0.9375 × 1 mm) and whose
   values run from 0 to 0.84.
3. A segmentation of the template into six classes, by multi-atlas joint label fusion
   (`antsJointLabelFusion.sh`) from 30 atlases: heads with six-class labels, which the scripts take
   from a folder named `OASIS30`. No PennBBL text describes these labels.
4. The brain mask is the six classes together, and the brain the template times the mask. The priors
   of classes 2 to 6 are the classes, binarized and smoothed (`SmoothImage`, sigma 1.0). The CSF
   prior is the first posterior of a three-class k-means segmentation of the brain with Atropos
   (Avants et al., 2011b). An R function of PennBBL's repository
   (`template/renormalizePriorsPreserveCSF.R`, run with ANTsR) then kept the CSF prior and scaled
   the other five so that the six sum to 1; they do, within 1e-5, on every voxel of the brain mask,
   and are 0 outside.
5. The dilated mask is the brain mask dilated by a sphere of 5 mm (`fslmaths -kernel sphere 5 -dilF`).

The folder of the final images is dated October 29, 2015 (`pncTemplate_20151029`). No script in
the repository makes the brain
probability map, which is close to the brain mask smoothed with a Gaussian of sigma 1 voxel (within
0.063), nor the 2 mm image of the brain; PennBBL distributed both with xcpEngine.

The six classes are CSF, cortical gray matter, white matter, deep gray matter, brainstem and
cerebellum, as xcpEngine names the priors (`PNC-priors-001-CSF` to `PNC-priors-006-Cerebellum`).
xcpEngine's documentation describes a generic six-class order with "5 to cerebellum, and 6 to
brainstem"; the PNC priors have the brainstem fifth and the cerebellum sixth (16.9 and 136.0 cm³).

The selection report is signed "BBL, et al", and no PennBBL text names the people who built the
template. TemplateFlow lists as its authors the 17 authors of Satterthwaite et al. (2016), the PNC's
data paper, and as its curator Rastko Ćirić, first author of Ciric et al. (2017), which describes
it.

## Files

Rastko Ćirić added the images to TemplateFlow in December 2018. Each holds the voxel values of its
counterpart in xcpEngine's `space/PNC`, with the array flipped along x and a header that TemplateFlow
wrote: xcpEngine's files store x reversed, with qform code 2 and sform code 1; TemplateFlow's stored
x in RAS order, with both codes 1 (scanner).

The two headers do not place the same voxel at the same position. For every voxel, TemplateFlow's
coordinates differ from xcpEngine's by (-3.36, +1, 0) mm in the `res-1` files and by
(-5.80, +1, 0) mm in the `res-2` file. PennBBL's original header is not public, so which copy keeps
it is unknown; TemplateFlow keeps its own. Users who combine TemplateFlow's PNC images with
xcpEngine's PNC-space files, such as its transforms between PNC and MNI space or the atlases it places
in PNC space, must correct for this shift.

In December 2026, the sform and qform codes of all images became 5 (template) instead of 1
(scanner), since their coordinates are those of the PNC template (`scripts/set_xform_codes.py`),
and the two masks are now stored as uint8 instead of float32, with the same values, 0 and 1
(`scripts/set_storage.py`). The other images keep their float32 data, bit for bit (see `CHANGES`).
TemplateFlow 2.0 renames `res-01` and `res-02` to `res-1` and `res-2`, and the prior of deep gray
matter from `label-SCGM` to `label-SGM`; the old names still serve the same files.

| Files | Content |
|---|---|
| `res-1` `T1w` | The template, 202 × 266 × 170 voxels of 0.9375 × 0.9375 × 1 mm (xcpEngine `PNC-9375x9375x1Head`) |
| `res-1` `desc-brain_T1w` | The template times the brain mask |
| `res-1` `desc-brain_mask` | Brain mask |
| `res-1` `desc-BrainCerebellumExtraction_mask` | The brain mask dilated by 5 mm (xcpEngine `MaskDilated`) |
| `res-1` `label-brain_probseg` | Brain probability map (xcpEngine `BrainPrior`) |
| `res-1` `label-{CSF,CGM,WM,SGM,BS,CBM}_probseg` | Tissue priors: CSF, cortical gray matter, white matter, deep gray matter, brainstem, cerebellum |
| `res-2` `desc-brain_T1w` | The brain at 2 mm, 94 × 124 × 85 voxels (xcpEngine `PNC-2x2x2`) |
| `tpl-PNC_participants.tsv` | The 120 participants (above) |

## License

CC BY 4.0 (`CC-BY-4.0`, in `LICENSE`), the license TemplateFlow has given the template since
December 2018. It is TemplateFlow's choice: PennBBL states no license for the images. Its scripts
repository has none, xcpEngine's MIT License covers that pipeline's GitHub repository, which does not
hold the images, and the papers that describe the template say nothing about it. The PNC's own data
are available only through dbGaP's controlled access.

## References

- Avants BB, Tustison NJ, Song G, Cook PA, Klein A, Gee JC (2011a). A reproducible evaluation of
  ANTs similarity metric performance in brain image registration. NeuroImage 54(3):2033-2044.
  https://doi.org/10.1016/j.neuroimage.2010.09.025
- Avants BB, Tustison NJ, Wu J, Cook PA, Gee JC (2011b). An open source multivariate framework for
  n-tissue segmentation with evaluation on public data. Neuroinformatics 9(4):381-400.
  https://doi.org/10.1007/s12021-011-9109-y
- Ciric R, Wolf DH, Power JD, Roalf DR, Baum GL, Ruparel K, Shinohara RT, Elliott MA, Eickhoff SB,
  Davatzikos C, Gur RC, Gur RE, Bassett DS, Satterthwaite TD (2017). Benchmarking of
  participant-level confound regression strategies for the control of motion artifact in studies of
  functional connectivity. NeuroImage 154:174-187. https://doi.org/10.1016/j.neuroimage.2017.03.020
- PennBBL. pncReproc2015Scripts: scripts for "re-processing PNC data in a consistent and
  reproducible fashion" (folder `template/`). https://github.com/PennBBL/pncReproc2015Scripts
- Satterthwaite TD, Elliott MA, Ruparel K, Loughead J, Prabhakaran K, Calkins ME, Hopson R,
  Jackson C, Keefe J, Riley M, Mentch FD, Sleiman P, Verma R, Davatzikos C, Hakonarson H, Gur RC,
  Gur RE (2014). Neuroimaging of the Philadelphia Neurodevelopmental Cohort. NeuroImage 86:544-553.
  https://doi.org/10.1016/j.neuroimage.2013.07.064
- Satterthwaite TD, Connolly JJ, Ruparel K, Calkins ME, Jackson C, Elliott MA, Roalf DR, Hopson R,
  Prabhakaran K, Behr M, Qiu H, Mentch FD, Chiavacci R, Sleiman PMA, Gur RC, Hakonarson H, Gur RE
  (2016). The Philadelphia Neurodevelopmental Cohort: a publicly available resource for the study of
  normal and abnormal brain development in youth. NeuroImage 124:1115-1119.
  https://doi.org/10.1016/j.neuroimage.2015.03.056
- Scott JC, Rosen AFG, Moore TM, Roalf DR, Satterthwaite TD, Calkins ME, Ruparel K, Gur RE, Gur RC
  (2019). Cannabis use in youth is associated with limited alterations in brain structure.
  Neuropsychopharmacology 44(8):1362-1369. https://doi.org/10.1038/s41386-019-0347-2
