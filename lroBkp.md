lroBkp (lroTools) Version: 01.00.00  
Copyright: 2026-2026 Lars Rockstroh <https://www.linkedin.com/in/larsrockstroh/>  
License: GNU Affero General Public License version 3 (AGPLv3).  
This software is provided "AS IS" WITHOUT ANY WARRANTY, details in AGPLv3.  
A copy of AGPLv3 is provided, also: <https://www.gnu.org/licenses/agpl-3.0.txt>  
Keep intact this notice including copyright, details in AGPLv3.
# lroBkp - Backup Program (lroTools)
This backup program utilizes hash files (sha512, md5) to detect changes and to verify the data integrity of source data and backup data across various storage technologies.
The hash files are compatible with binary hash files (sha512sum, md5sum).

## Key Features
* Protection of data integrity when copying data across various storage technologies and file systems 
(thumb drive, external SDD, optical media, NAS, cloud storage)
* Tampering protection for the backup
* Interoperability
* Multiple backup locations for the same source data
* Incremental backups on a per-file basis

## Motivation
Backups and source data may be copied from one media to another for long-term storage, such as from local drive to USB thumb drive or NAS.
Bit-flips may occur during storage and during copy operations due to memory errors and single-event upsets (<https://en.wikipedia.org/wiki/Bit_flipping>).
Consumer electronics hardware may not provide detection in such scenarios.

Other backup software and file systems provide detection via parity or checksum,
but those mechanisms are often limited to specific storage technologies, file systems or operating systems.
The protection might not be continuous in the moment the data is copied across different storage technologies or file systems.

This backup program uses hash files (sha512, md5) to detect changes and to verify the data integrity of source data and backup data.
By using hash files as dedicated files of the file system, those hash files are copied together with the data.
Thus, protection remains continuous when the data is copied across different storage technologies or file systems.

## Manual
Note: The terminology and naming of this manual are based on the naming in the source code of the program.
For this reason, some terms are written without spaces or with underscores instead of spaces.

### Calling lroBkp
lroBkp is a CLI program written in Python. Calling **lroBkp.py** without arguments lists the available functions and their arguments.  

* The functions and their arguments are command-line arguments when calling **lroBkp.py**.
The function is the first command-line argument.
* The functions correspond to function calls inside the Python file.   

### Getting Started (Folder Structure, Procedure for Backup)
lroBkp operates on three major directories:

* **[Path_SourceData\]**
	* Contains the source data files that are subject to backup
    * lroBkp does not create or modify files in this directory
* **\[Path_Local\]**
	* Located in the same path as the directory \[Path_SourceData\] 
	* Naming convention: \[NameWithoutUnderscore\]\_\[Path_SourceData\]  
		* The last part of the name of \[Path_Local\] equals the full name of \[Path_SourceData\]
    * Contains local HashFiles (Source_HashFiles, Master_HashFiles, Temp_HashFiles) 
* **\[Path_Remote\]**
    * Contains the backed-up data
    * Contains remote HashFiles (Backup_HashFiles)
    * Assumptions
	    * This path is only available during creation of backup, checking of backup and restoring from backup
	    * This path has limited random access performance

The step-by-step guide of the next subsection uses the following locations for the above-mentioned directories:

* \[Path_SourceData\] /home/User/My_Data
    * Contains the file "DataFile1.txt"
* \[Path_Local\] /home/User/BkpUSB_My_Data
* \[Path_Remote\] /mnt/USB_Drive/Backup1_My_Data

```
/home/User/My_Data/                         ([Path_SourceData])
  DataFile1.txt
```

#### Step 0: Create_Project
Call: `lroBkp.py Create_Project /home/User/BkpUSB_My_Data /mnt/USB_Drive/Backup1_My_Data MasterUSB1`

* lroBkp creates the directories and files as shown in results below.

Result:

```
/home/User/My_Data/                         ([Path_SourceData])
  DataFile1.txt
  
/home/User/BkpUSB_My_Data/                  ([Path_Local])
  Source/
    0000-00-00_00-00-00_Empty_Source.sha512 (Empty)
  Master/
    MasterUSB1_Master.sha512
      HashEntry for 0000-00-00_00-00-00_Empty_Backup.sha512

/mnt/USB_Drive/Backup1_My_Data/             ([Path_Remote])
  Backup/
    0000-00-00_00-00-00_Empty_Backup.sha512 (Empty)
```

#### Step 1: Create_HashFile
Call: `cd /home/User/BkpUSB_My_Data`  
Call: `lroBkp.py Create_HashFile Source S1 ""`

* lroBkp creates a Source_HashFile with the name "S1" and with the current timestamp in the filename and with no exclusion patterns (see section below).
    * The Source_HashFile contains a HashEntry with hash and relative path for each file in \[Path_SourceData\].
* lroBkp checks all HashEntries in the created Source_HashFile.
* Note: Each Source_HashFile contains the hashes of the source data at the time \[Timestamp\] based on the directory \[Path_SourceData\].
* Note: For creating the Source_HashFile, availability of \[Path_Remote\] is not required.

Result:

```
/home/User/My_Data/                         ([Path_SourceData])
  DataFile1.txt
  
/home/User/BkpUSB_My_Data/                  ([Path_Local])
  Source/
    0000-00-00_00-00-00_Empty_Source.sha512 (Empty)
    2026-02-12_15-30-20_S1_Source.sha512
  Master/
    MasterUSB1_Master.sha512
      HashEntry for 0000-00-00_00-00-00_Empty_Backup.sha512
 
/mnt/USB_Drive/Backup1_My_Data/             ([Path_Remote])
  Backup/
    0000-00-00_00-00-00_Empty_Backup.sha512 (Empty)
```

#### Step 2: Create_Backup
Call: `lroBkp.py Create_Backup Source/2026-02-12_15-30-20_S1_Source.sha512 Master/MasterUSB1_Master.sha512`

* lroBkp checks the HashEntry of the last Backup_HashFile in MasterUSB1_Master.sha512 for validity.
* lroBkp compares the HashEntries of the last Backup_HashFile in MasterUSB1_Master.sha512 against
  the HashEntries of 2026-02-12_15-30-20_S1_Source.sha512. This determines new files and modified source data files.
    * lroBkp creates a Temp_HashFile with HashEntries of the new and modified source data files.
    * lroBkp copies the new and modified source data files to /mnt/USB_Drive/Backup1_My_Data/2026-02-12_15-30-20/
    * lroBkp reads back the copied files from the remote location and confirms validity based on hashes.
* lroBkp creates the Backup_HashFile /mnt/USB_Drive/Backup1_My_Data/2026-02-12_15-30-20_S1_Backup.sha512
	* The newly created Backup_HashFile contains HashEntries for all backed-up source data files, including previously backed-up files that have not been deleted.
	    * Note: Deleted source data files of \[Path_SourceData\] are still present in the backup and the hashes are available in the previous Backup_HashFiles.
    * Note: Each Backup_HashFile contains the hashes of the source data at the time \[Timestamp\] based on the directories \[Path_Remote\]/\[Timestamp\].
    * Note: For each Backup_HashFile, a corresponding timestamp directory \[Path_Remote\]/\[Timestamp\] is created, even if no files are copied into this directory.
* lroBkp creates a HashEntry for the new Backup_HashFile and appends this HashEntry to the Master_HashFile.
    * Note: Each Master_HashFile contains the hashes of the Backup_HashFiles in directory \[Path_Remote\]/Backup.

Result:

```
/home/User/My_Data/                         ([Path_SourceData])
  DataFile1.txt
  
/home/User/BkpUSB_My_Data/                  ([Path_Local])
  Source/
    0000-00-00_00-00-00_Empty_Source.sha512 (Empty)
    2026-02-12_15-30-20_S1_Source.sha512
  Master/
    MasterUSB1_Master.sha512
      HashEntry for 0000-00-00_00-00-00_Empty_Backup.sha512
      HashEntry for 2026-02-12_15-30-20_S1_Backup.sha512
 
/mnt/USB_Drive/Backup1_My_Data/             ([Path_Remote])
  2026-02-12_15-30-20/
    DataFile1.txt
  Backup/
    0000-00-00_00-00-00_Empty_Backup.sha512 (Empty)
    2026-02-12_15-30-20_S1_Backup.sha512
```

#### Step 3: Copy_From_HashFile (Restore from Backup)
Call: `lroBkp.py Copy_From_HashFile /mnt/USB_Drive/Backup1_My_Data/Backup/2026-02-12_15-30-20_S1_Backup.sha512 /home/User/Restored_My_Data`

* lroBkp copies the files based on HashEntries in 2026-02-12_15-30-20_S1_Backup.sha512 to /home/User/Restored_My_Data
* lroBkp verifies the copied files based on the hashes in 2026-02-12_15-30-20_S1_Backup.sha512

Result:

```
/home/User/My_Data/                         ([Path_SourceData])
  DataFile1.txt
  
/home/User/BkpUSB_My_Data/                  ([Path_Local])
  Source/
    0000-00-00_00-00-00_Empty_Source.sha512 (Empty)
    2026-02-12_15-30-20_S1_Source.sha512
  Master/
    MasterUSB1_Master.sha512
      HashEntry for 0000-00-00_00-00-00_Empty_Backup.sha512
      HashEntry for 2026-02-12_15-30-20_S1_Backup.sha512
 
/mnt/USB_Drive/Backup1_My_Data/             ([Path_Remote])
  2026-02-12_15-30-20/
    DataFile1.txt
  Backup/
    0000-00-00_00-00-00_Empty_Backup.sha512 (Empty)
    2026-02-12_15-30-20_S1_Backup.sha512
 
/home/User/Restored_My_Data/
  DataFile1.txt
```

### Logging and Temporary Files
#### Folder "Temp"
When calling lroBkp with command-line arguments, it creates the directory "Temp" in the current working directory:

* **\[CurrentWorkingDirectory\]/Temp**
    * lroBkp.log (for logging)
    * When creating HashFiles, the HashFiles are first created here and then stored to their final destination after creation.
    * When reading HashEntries of HashFiles, the HashFiles are first loaded to this location before reading the HashEntries.
    * Created HashFiles can have the Temp directory as final destination in some use cases.
* Recommendation is to run lroBkp in \[Path_Local\] so that Temp is created as \[Path_Local\]/Temp.

#### Logging to stderr and lroBkp.log

* Information of program execution including errors is written to stderr and to **\[CurrentWorkingDirectory\]/Temp/lroBkp.log**
* Clearing of **Temp/lroBkp.log**: `echo "" > Temp/lroBkp.log`
* Note: Printouts (see section below) are printed to stdout

### Terminology and Conventions

* \[Timestamp\]: yyyy-mm-dd_hh-mm-ss
	* Timestamp is related to the time of creation of HashFiles and is unrelated to metadata of the source data files
* \[Extension\] of HashFiles: ".sha512" or ".md5"
* \[Type\] of HashFiles: "Source", "Backup", "Master, "Temp" 
    * HashFiles must be located in a directory with a name that is identical to their \[Type\]
        * Exception: The directory "Temp" can contain HashFiles of all Types
    * HashFiles must have a filename ending with "_\[Type\]\[Extension\]"
* Source_HashFiles and Backup_HashFiles must have a name beginning with \[Timestamp\]
* Backup_HashFiles typically have the same name as the Source_HashFile that they are based upon, except for the type 
* Naming convention for HashFiles: Avoid spaces and special characters; underscores allowed
* Filepaths (location and filename) for each HashFile type:
    * Source: \[Path_Local\]/Source/\[Timestamp\]\_\[Name\]\_Source\[Extension\]
    * Master: \[Path_Local\]/Master/\[Name\]\_Master\[Extension\]
    * Backup: \[Path_Remote\]/Backup/\[Timestamp\]\_\[Name\]\_Backup\[Extension\]
    * Temp: \[CurrentWorkingDirectory\]/Temp/\[Name\]\_Temp\[Extension\]

### HashFiles
The first line of each HashFile is a comment. The remaining lines are HashEntries, each consisting of a hash and a relative FilePath.

#### DataPath of HashFiles
A HashFile contains HashEntries, each HashEntry with the hash and a FilePath. The FilePath is not an absolute path but a path that is relative to the DataPath of that particular HashFile. 
The DataPath needs to be joined with the relative FilePath of a HashEntry in order to get the full absolute path of each HashEntry.

The **\[DataPath\]** of the HashFile is defined in dependence of the HashFile type:

* Source_HashFile: \[Path_SourceData\] (which is related to the location of the Source_HashFile).
* Backup_HashFile: \[Path_Remote\] (which is related to the location of the Backup_HashFile).
* Master_HashFile: The DataPath is given by the comment line of the Master_HashFile.
* Temp_HashFile: The DataPath is given by the comment line of the Master_HashFile.

#### Comment Line of HashFiles
The comment line is used as follows in dependence of the HashFile type:

* Source_HashFile: The comment represents the exclusion patterns that were used when processing the files in \[Path_SourceData\].
* Backup_HashFile: The comment represents the exclusion patterns of the Source_HashFile that the Backup_HashFile is based upon. 
* Master_HashFile: The comment represents the DataPath for the HashEntries of the HashFile.
* Temp_HashFile: The comment represents the DataPath for the HashEntries of the Temp_HashFile.

When processing a HashFile, the DataPath of the HashFile must be accessable/readable.

#### Exclusion Patterns for the Creation of Source_HashFiles
* When creating Source_HashFiles with `lroBkp.py Create_HashFile`,
the comment argument is used to provide a list of strings, separated by space.
    * Example for two exclusion patterns: `lroBkp.py Create_HashFile Path_Source Source_HashFile_Name ".svn .tmp"`
* Each string represents an exclusion pattern during processing of \[Path_SourceData\].
* Exclusions are logged.
* Exclusions can apply to filenames and to directories.
* Not supported in exclusion pattern:
    * Wildcard characters (?, *)
    * Space
* Provide an empty string ("") when no exclusion patterns should be used.
    * `lroBkp.py Create_HashFile Path_Source Source_HashFile_Name ""`


### Status Printouts and Printout Summaries
The functions Check_HashFile and Compare_HashFiles provide a printout summary for each processed HashFile
and optionally a status printout to `stdout` for each processed HashFile.

Printout definition:

* u: Unchanged
* d: Deleted
* c: Changed
* n: New

For the optional printout for each processed HashEntry, the printouts must be selected via command-line argument.
A typical option is `dcn` or `""` for no HashEntry printout.

The function Check_HashFile only provides "Unchanged", "Deleted", "Changed" but not "New".

Some lroBkp operations printout the status of HashEntries in case of unexpected situations.

## Use Cases

### Detecting Changes to the Source Data
Changes to the source data are expect in dependence of the use case scenario.
Changes are detected by creating a new Source_HashFile and then comparing the new Source_HashFile against
a previous Source_HashFile or against a previous Backup_HashFile.
Call `lroBkp.py Compare_HashFiles` for details.

### Detecting Changes to the Backup (Tampering Detection)
The backup consists of the backed-up data files and the corresponding Backup_HashFiles.

#### Detecting Changes to the Backed-up Data Files
The backed-up data files can be checked against the Backup_HashFiles that are stored with the backed-up data files, either by calling
`lroBkp.py Check_HashFile FilePath_HashFile dc`
or by calling md5sum/sha512sum in the corresponding \[DataPath\] directory:
`md5sum -c Backup_HashFile_FilePath` or
`sha512sum -c Backup_HashFile_FilePath`

#### Detecting Changes to the Backup_HashFiles
For each Backup_HashFile, a HashEntry is created in the Master_HashFile besides the source data.
The Backup_HashFiles can be checked against the Master_HashFile by calling `lroBkp.py Check_HashFile Master_HashFile_FilePath` or by calling md5sum/sha512sum in the corresponding \[DataPath\] directory.
In case of a mismatch, it is up to the user to decide if the mismatch is due to a change to an invalid Master_HashFile or due to invalid Backup_HashFiles, for example by comparing against other backups.  
A new Master_HashFile based on existing Backup_HashFiles can be created by calling: `lroBkp.py Create_HashFile [Path_Local]/Master MasterNameWoType [Path_Remote]`

### Multiple Backup Locations for the Same Source Data (Multiple Master_HashFiles)
In order to backup the same source data to multiple (remote) backup locations, multiple Master_HashFiles can be created in \[Path_Local\]/Master.
There is one Master_HashFile for each directory \[Path_Remote\].

### Archive Scenario: Using only Source_HashFiles without Creating Backup_HashFiles
In an archive scenario, where files are only added but not expected to be deleted or modified,
the following approach might be sufficient:

* Only create Source_HashFiles.
* Copy new source data files from \[Path_SourceData\] and the directory \[Path_Local\] including new Source_HashFiles to a remote backup location without lroBkp.
* Check the copied data at the backup location with `lroBkp.py CheckHashFile` and `lroBkp.py Compare_HashFiles` or with md5sum/sha512sum.

### Usage of md5sum / sha512sum
#### Compatibility of HashFiles with md5sum / sha512sum
HashFiles created with lroBkp can be processed with md5sum / sha512sum but not the other way around.  
lroBkp requires HashFiles with the first line being a comment and with the HashEntries sorted in a specific order.

#### Verification of HashFiles with md5sum / sha512sum
Change the current working directory to the corresponding \[DataPath\] directory (see section above) and run `md5sum -c` or `sha512sum -c` with the corresponding HashFile. 


## Remarks
### Limitations
* Links (symbolic links, hard links) are treated as normal files/directories
* Spaces not supported for exclusion patterns
* Accesses only mounted file systems
* Does not detect duplicates or moved files
* When something goes wrong, which is logged, then the user must clean up manually
* No progress bar


### Notes on Storages with Limited Random Access Performance
When restoring or verifying from storage with limited random access performance such as optical media,
the recommendation is to create a disc image and then to operate on the mounted disc image.

### How to Ensure that No Source Data File was Missed during Creation of a Source_HashFile
To ensure that no error such as bit-flip occurred during the creation of a HashFile, the HashFile can be
created a second time directly after the first one. The files should be identical.

### Size of HashFiles (Source_HashFile and Backup_SourceFile)
The size of a HashFile reaches Megabytes for ten thousands of source data files, because a HashFile contains
the hashes and paths of all source data files. By using diff between two HashFiles (and patch for restoration), the space required could be be reduced.

## Supported Platforms, Testing
| Platform                      | Status             |
| :---------------------------- | :----------------- |
| Lubuntu 24.04, Python 3.12    | Initial testing    |

## Changelog

#### Version 01.00.00
* Initial release
