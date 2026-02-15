#!/bin/python3
C_HeaderA="""\
lroBkp (lroTools) Version: 01.00.00
Copyright: 2026-2026 Lars Rockstroh <https://www.linkedin.com/in/larsrockstroh/>
License: GNU Affero General Public License version 3 (AGPLv3).
This software is provided "AS IS" WITHOUT ANY WARRANTY, details in AGPLv3.
A copy of AGPLv3 is provided, also: <https://www.gnu.org/licenses/agpl-3.0.txt>
Keep intact this notice including copyright, details in AGPLv3.
--------------------------------------------------------------------------------\
"""
import os
import shutil
import sys
import traceback
import logging
import collections
HashEntry = collections.namedtuple('HashEntry', 'Hash Timestamp Path File')
HashFile = collections.namedtuple('HashFile', 'FilePath FilePathStore Type Name Timestamp Comment DataPath MetaPath')

def ExceptionHandler(Type, Value, Tb):
    logging.error(str(Value), exc_info=True) #, stack_info=True)
class Log_cls:    
    def __init__(self, Log_Filename):
        self.TempPath = os.path.join(os.path.abspath(os.curdir), "Temp") # Also used for temporary HashFiles
        os.makedirs(self.TempPath, exist_ok=True)
        sys.excepthook = ExceptionHandler                                # Comment this line for debugging
        
        self.Indentation = 0
        logging.basicConfig(
            level=logging.INFO,
            encoding="utf-8",
            format="{asctime}_{levelname}: {message}",
            style="{",
            datefmt="%Y-%m-%d_%H-%M-%S",
            handlers=[
            logging.FileHandler(os.path.join(self.TempPath, Log_Filename)),
            logging.StreamHandler(sys.stderr)]
            )
        
    def info(self, Msg, Indent_Change=0):
        Msg = Msg.replace('\n', '\n' + ' '*(26 + self.Indentation)) # 26 = len( "{asctime}_{levelname}: " )
        logging.info(' '*self.Indentation + Msg)
        self.Indentation = self.Indentation + Indent_Change
        
class Timestamp_cls:
    NumericSlices = [slice(0,4), slice(5,7), slice(8,10), slice(11,13), slice(14,16), slice(17,19)]
    Len = 19
    @staticmethod
    def Create():
        import datetime
        return datetime.datetime.now().isoformat(sep='_', timespec='seconds').replace(':','-')
    @classmethod
    def Split(cls, String):
        for k in cls.NumericSlices:
            if not(String[k].isdigit()):
                return None, String
        return String[:cls.Len], String[cls.Len+1:] # Discard the delimiter
    @staticmethod
    def Zero():
        return "0000-00-00_00-00-00"
        
class Comment_cls:
    @staticmethod
    def Get(File_Handle, FilePath):
        Line = File_Handle.readline().rstrip('\n')
        if (Line[0] != "#"):
            raise ValueError("Comment line not found in: " + FilePath)
        return Line[1:]
    @staticmethod
    def Write(File_Handle, Comment):
        print("#" + Comment, file=File_Handle)

import hashlib, time
class C_Hash:           # Constants
    Algo = 0            # Change this value to switch between md5 and sha512
    FileExtension =   [".sha512",         ".md5"      ][Algo]
    Func =            [hashlib.sha512,    hashlib.md5 ][Algo]
    DigitLength =     [128,               32          ][Algo]
    FileBufferSize = 2**16

def CalcHash(FilePath):
    HashObj = C_Hash.Func()
    with open( FilePath , "rb" ) as FileHandle:
        Buffer = [1]
        while Buffer:
            Buffer = FileHandle.read(C_Hash.FileBufferSize)
            HashObj.update(Buffer)
    return HashObj.hexdigest()

def ParseHashLine(Line, ExternalTimestamp):
    #If no external Timestamp is provided then Timestamp must be present and must be extracted from Line
    if (Line == ""):
        return []
    Line = Line.rstrip('\n')
    Hash = Line[:C_Hash.DigitLength]
    try:
        int(Hash[:4],16)    # Check that the first four digits are hexadecimal
    except:
        raise ValueError("Non hexadecimal hash in ParseBackupLine: " + Line)
    Line = Line[C_Hash.DigitLength+1:] # Skip the delimiting space after hash
    Path, Filename = os.path.split(Line)
    
    if Filename == "":
        raise ValueError("Empty filename in ParseBackupLine: " + Line)

    Timestamp = ExternalTimestamp
    if not(ExternalTimestamp):
        Timestamp, Path = Timestamp_cls.Split(Path)
        if not(Timestamp):
            raise ValueError("Unexpected Path in ParseBackupLine: " + Line)

    return HashEntry(Hash=Hash, Timestamp=Timestamp, Path=Path, File=Filename)

def Copy_From_HashFile(HashFile_FilePath, Destination_Path):
    Old_HashFile_Obj = HashFile_Obj(HashFile_FilePath)
    HashFile_Obj_Op(Old_HashFile_Obj, "Loading")
    Copy_From_HashFile_Obj(Old_HashFile_Obj, Destination_Path)

def Copy_From_HashFile_Obj(Old_HashFile_Obj, Destination_Path, Printouts="dcn"):
    Log.info("Starting: Copying_From_HashFile_Obj to " + Destination_Path, +1)

    FilenameWoExtenstion, Extension = os.path.splitext(Old_HashFile_Obj.FilePath)
    _, OldFilename = os.path.split(FilenameWoExtenstion)

    Temp_FilePath = os.path.join(os.path.abspath(Log.TempPath), "Copied_" + OldFilename + "_Temp" + C_Hash.FileExtension)
    Temp_HashFile_Obj = HashFile_Obj(Temp_FilePath, Destination_Path)

    PrintDiff = PrintDiff_cls(Printouts)
    atime = time.time()
    with open(Old_HashFile_Obj.FilePath) as Fh_Old:
        Comment_cls.Get(Fh_Old, Old_HashFile_Obj.FilePath)
        while True:
            Entry_Old = ParseHashLine(Fh_Old.readline(), HashFile.Timestamp)
            if not (Entry_Old):
                break
            Entry_PathFile = os.path.join(Old_HashFile_Obj.DataPath, Entry_Old.Path, Entry_Old.File)
            if (not os.path.exists(Entry_PathFile)):
                PrintDiff.Callback("d", Entry_Old)
                continue
            if (Old_HashFile_Obj.Type == "Backup"):
                _, New_SubPath = Timestamp_cls.Split(Entry_Old.Path)
            else:
                New_SubPath = Entry_Old.Path
            CopyTo_Path = os.path.join(Destination_Path, New_SubPath)
            os.makedirs(CopyTo_Path, exist_ok=True)
            try:
                shutil.copy(Entry_PathFile, CopyTo_Path)                        # Try to copy file metadata...
            except OSError as e:
                if "copymode" not in traceback.format_tb(e.__traceback__)[1]:   # ... but ignore issues with metadata
                    raise e
            PrintDiff.Callback("u", Entry_Old)
    Log.info("Finished: Copying files in seconds: " + str(time.time()-atime))
    PrintDiff_Summary_Copied = PrintDiff.Summary()
    if (PrintDiff_Summary_Copied["u"] != PrintDiff_Summary_Copied["Total"]):
        raise ValueError("Copying_From_HashFile_Obj: Files from HashFile not found in file system")

    Create_HashFile_FromFiles(Temp_HashFile_Obj) # Create a Temp_HashFile for the copied files

    PrintDiff = PrintDiff_cls("dc") # If there were files in dst previously then those will be shown as (n)ew in the summary
    Compare_HashFiles_Obj(Old_HashFile_Obj, Temp_HashFile_Obj, PrintDiff.Callback)
    PrintDiff_Summary_Compared = PrintDiff.Summary()
    if (PrintDiff_Summary_Copied["u"] != PrintDiff_Summary_Compared["u"]):
        raise ValueError("Copy_From_HashFile_Obj: Mismatch when comparing Temp_HashFile of copied data to original HashFile")
    Log.info("Finished: Copying_From_HashFile_Obj", -1)
    return Temp_HashFile_Obj

def Compare_HashEntries(HashEntry_A, HashEntry_B):
    if (HashEntry_A.Path < HashEntry_B.Path):
        return "<"
    if (HashEntry_A.Path > HashEntry_B.Path):
        return ">"
    # HashEntry_A.Path == HashEntry_B.Path from hereon
    if (HashEntry_A.File < HashEntry_B.File):
        return "<"
    if (HashEntry_A.File > HashEntry_B.File):
        return ">"
    # HashEntry_A.File == HashEntry_B.File from hereon
    if (HashEntry_A.Hash == HashEntry_B.Hash):
        return "="
    return "!"

def Check_HashFile_Obj(HashFile, Printouts="dcn"):
    Log.info("Starting: Check_HashFile_Obj: " + HashFile.FilePath, +1)
    Log.info("DataPath: " + HashFile.DataPath)
    PrintDiff = PrintDiff_cls(Printouts)
    atime = time.time()
    with open(HashFile.FilePath) as Fh_Old:
        Comment_cls.Get(Fh_Old, HashFile.FilePath) 
        while True:
            Entry_Old = ParseHashLine(Fh_Old.readline(), HashFile.Timestamp)
            if not (Entry_Old):
                break
            Entry_PathFile = os.path.join(HashFile.DataPath, Entry_Old.Path, Entry_Old.File)
            if (not os.path.exists(Entry_PathFile)):
                PrintDiff.Callback("d", Entry_Old)
                continue
            HashDigit = CalcHash(Entry_PathFile)
            if (HashDigit != Entry_Old.Hash):
                PrintDiff.Callback("c", Entry_Old)
                continue
            PrintDiff.Callback("u", Entry_Old)
            #continue
    PrintDiff_Summary = PrintDiff.Summary()
    Log.info("Finished: Check_HashFile_Obj in seconds: " + str(time.time()-atime), -1)
    return PrintDiff_Summary

def Create_HashFile_FromFiles(HashFile):
    Log.info("Starting: Create_HashFile_FromFiles: " + HashFile.FilePath, +1)
    Log.info("DataPath: " + HashFile.DataPath)
    atime = time.time()
    ScanPath = HashFile.DataPath
    Exclusions = []
    if (HashFile.Type == "Source"):
        Exclusions = HashFile.Comment.split(' ')
        if Exclusions == ['']:
            Exclusions = [] 
        Log.info("Exclusions: " + str(Exclusions))
    with open(HashFile.FilePath, "w") as File_Handle:
        Comment_cls.Write(File_Handle, HashFile.Comment)
        AllFolders = [ScanPath]
        while AllFolders:
            CurrentFolder = AllFolders.pop(0)
            CurrentPath_Files   = []
            CurrentPath_Dirs    = []
            for Entry in os.scandir(CurrentFolder):
                ToBeExcluded = 0
                for Exclusion in Exclusions:
                    if Exclusion in Entry.path:
                        ToBeExcluded = 1
                if ToBeExcluded:
                    print("e: " + Entry.path)
                    continue
                if Entry.is_dir():
                    CurrentPath_Dirs.append(Entry.path)#insert(0?
                    CurrentPath_Dirs.sort()
                else:
                    CurrentPath_Files.append(Entry.path)#insert(0?
                    CurrentPath_Files.sort()

            if CurrentPath_Files:
                for k in CurrentPath_Files:
                    HashDigit = CalcHash(k) 
                    print(HashDigit, os.path.relpath(k, ScanPath), file=File_Handle)
            AllFolders[:0] = CurrentPath_Dirs
    Log.info("Finished: Create_HashFile_FromFiles in seconds: " + str(time.time()-atime), -1)
    
def Compare_HashFiles_Obj(HashFile_Old, HashFile_New, Callback):
    #u: unchanged, #d: deleted (not present in newfile), n: new (not present in old file), c: changed Checksum
    Log.info("Starting: Compare_HashFiles_Obj ", +1)
    Log.info("Old_HashFile_FilePath: " + HashFile_Old.FilePath)
    Log.info("New_HashFile_FilePath: " + HashFile_New.FilePath)
    ExternalTimestamp_Old = HashFile_Old.Timestamp #Default
    if (HashFile_Old.Type == "Backup"):
        ExternalTimestamp_Old = None
    ExternalTimestamp_New = HashFile_New.Timestamp #Default
    if (HashFile_New.Type == "Backup"):
        ExternalTimestamp_New = None
        
    with open(HashFile_Old.FilePath) as Fh_Old:
        with open(HashFile_New.FilePath) as Fh_New:
            Comment_cls.Get(Fh_Old, HashFile_Old.FilePath)
            Comment_cls.Get(Fh_New, HashFile_New.FilePath)
            Entry_Old = ParseHashLine(Fh_Old.readline(), ExternalTimestamp_Old)
            Entry_New = ParseHashLine(Fh_New.readline(), ExternalTimestamp_New)
            while True:
                if not(Entry_Old):
                    while (Entry_New):
                        Callback("n", Entry_New)
                        Entry_New = ParseHashLine(Fh_New.readline(), ExternalTimestamp_New)
                    break                
                if not(Entry_New):
                    while (Entry_Old):
                        Callback("d", Entry_Old)
                        Entry_Old = ParseHashLine(Fh_Old.readline(), ExternalTimestamp_Old)
                    break
                CompRes = Compare_HashEntries(Entry_Old, Entry_New)
                if CompRes == "<":
                    Callback("d", Entry_Old)
                    Entry_Old = ParseHashLine(Fh_Old.readline(), ExternalTimestamp_Old)
                    continue
                if CompRes == ">":
                    Callback("n", Entry_New)
                    Entry_New = ParseHashLine(Fh_New.readline(), ExternalTimestamp_New)
                    continue
                if CompRes == "=":
                    Callback("u", Entry_Old)
                else:
                    Callback("c", Entry_New)
                Entry_Old = ParseHashLine(Fh_Old.readline(), ExternalTimestamp_Old)
                Entry_New = ParseHashLine(Fh_New.readline(), ExternalTimestamp_New)
                #continue
    Log.info("Finished: Compare_HashFiles_Obj", -1)

class PrintDiff_cls:
    def __init__(self, Printout="", FileHandle=None):
        self.Printout   = Printout
        self.FileHandle = FileHandle
        self.Results    = {"u": 0, "d": 0, "c": 0, "n": 0}
    def Callback(self, Status, Entry):
        if Status in self.Printout:
            print(Status, Entry.Timestamp, os.path.join(Entry.Path,Entry.File))
        self.Results[Status] = self.Results[Status] + 1
    def Callback_File(self, Status, Entry):
        if Status in self.Printout:
            print(Entry.Hash, os.path.join(Entry.Path, Entry.File), file=self.FileHandle)
        self.Results[Status] = self.Results[Status] + 1
    def Callback_Backup(self, Status, Entry):
        if Status in self.Printout:
            print(Entry.Hash, os.path.join(Entry.Timestamp, Entry.Path, Entry.File), file=self.FileHandle)
        self.Results[Status] = self.Results[Status] + 1
    def Summary(self):
        self.Results["Total"] = sum(self.Results[k] for k in self.Results)
        Log.info("  Printout Summary: " + str(self.Results))
        return self.Results

def Create_Backup(Source_HashFile_FilePath, Master_HashFile_FilePath):
    Log.info("Starting: Create_Backup", +1)
    Source_HashFile = HashFile_Obj(Source_HashFile_FilePath)
    Master_HashFile = HashFile_Obj(Master_HashFile_FilePath)

    HashFile_Obj_Op(Master_HashFile, "Loading")
    with open(Master_HashFile.FilePath) as File_Handle: # Get the last Backup_HashFile from the last line of Master_HashFile
        for LastLine in File_Handle:
            pass
    HashEntry = ParseHashLine(LastLine, Timestamp_cls.Zero())
    
    OldBackup_FilePath = os.path.join(Master_HashFile.DataPath, HashEntry.Path,HashEntry.File)
    NewBackup_FilePath = os.path.join(Master_HashFile.DataPath, Source_HashFile.Name + "_Backup" + C_Hash.FileExtension)

    OldBackup_HashFile = HashFile_Obj(OldBackup_FilePath)
    NewBackup_HashFile = HashFile_Obj(NewBackup_FilePath, Source_HashFile.Comment) # New Backup_HashFile gets comment line from Source_HashFile

    NewBackup_Files_FilePath =  os.path.join(os.path.split(Master_HashFile.DataPath)[0], Source_HashFile.Timestamp)
    os.makedirs(NewBackup_Files_FilePath, exist_ok=False)

    HashFile_Obj_Op(OldBackup_HashFile, "Loading")   
    Log.info("Checking hash of: " + OldBackup_HashFile.FilePath)
    OldBackup_HashFile_Hash = CalcHash(OldBackup_HashFile.FilePath)
    if (OldBackup_HashFile_Hash != HashEntry.Hash):
        raise ValueError("Hash mismatch (calculated, expected): " + OldBackup_HashFile_Hash +" "+ HashEntry.Hash)

    Log.info("Creating new Backup_HashFile " + NewBackup_HashFile.FilePath) # Based on old Backup_HashFile and new Source_HashFile
    with open(NewBackup_HashFile.FilePath, "w") as File_Handle:
        Comment_cls.Write(File_Handle, Source_HashFile.Comment)
        PrintDiff = PrintDiff_cls("ucn", File_Handle)
        Compare_HashFiles_Obj(OldBackup_HashFile, Source_HashFile, PrintDiff.Callback_Backup)

    Log.info("BackUp files (new, changed) to "+ NewBackup_Files_FilePath) # Based on old Backup_HashFile and new Backup_HashFile
    HashFile_ToCopy = HashFile_Obj(os.path.join(Log.TempPath,'BackUp_' + NewBackup_HashFile.Name + '_Temp') + C_Hash.FileExtension, Source_HashFile.DataPath)                                   
    Compare_HashFiles_To_HashFile(OldBackup_HashFile, Source_HashFile, HashFile_ToCopy, "cn")

    Copy_From_HashFile_Obj(HashFile_ToCopy, NewBackup_Files_FilePath, Printouts="dcn")  # Copy files to backup location
    HashFile_Obj_Op(NewBackup_HashFile, "Storing")                                      # Storing new Backup_Hashfile to backup location

    Log.info("Appending new Backup_HashFile as HashEntry to Master_HashFile")
    NewBackup_HashFile_Hash = CalcHash(NewBackup_HashFile.FilePath)
    with open(Master_HashFile.FilePath, "a") as File_Handle:
        print(NewBackup_HashFile_Hash, os.path.split(NewBackup_HashFile.FilePath)[1], file=File_Handle)
    HashFile_Obj_Op(Master_HashFile, "Storing")
    Log.info("Finished: Create_Backup", -1)
  
def HashFile_Obj(FilePath, Comment = None):
    FilePath = os.path.abspath(FilePath)
    if os.path.exists(FilePath): #if file exists then extract comment from first line
        if (Comment != None):
            raise ValueError("HashFile_Obj: File already exists but comment for creation provided: " + FilePath)
        with open(FilePath) as File_Handle:
            Comment = Comment_cls.Get(File_Handle, FilePath)
    else:
        if (Comment == None):
            raise ValueError("HashFile_Obj: File does not exist but no comment for creation provided: " + FilePath)

    Path, Filename = os.path.split(FilePath)

    FilenameWoExtenstion, Extension = os.path.splitext(Filename)
    if (Extension != C_Hash.FileExtension):
        raise ValueError("HashFile_Obj: Expected file extension " + C_Hash.FileExtension +" "+ FilePath)

    Name = FilenameWoExtenstion[:FilenameWoExtenstion.rfind('_')]
    Type = FilenameWoExtenstion[FilenameWoExtenstion.rfind('_')+1:] #rfind returns -1 if not found (i.e. in case of Master)
    if Type not in ["Source", "Backup", "Master", "Temp"]:
        raise ValueError("HashFile_Obj: Type not in [Source, Backup, Master, Temp] " + FilePath)

    Timestamp, _ = Timestamp_cls.Split(FilenameWoExtenstion)
    if (Type in ["Master", "Temp"]): #Master file name has no timestamp and gets default timestamp.
        Timestamp = Timestamp_cls.Zero()
    if not Timestamp:
        raise ValueError("HashFile_Obj: Filename does not start with timestamp " + FilePath)    

    MetaPath, SubDirectory = os.path.split(Path)
    if Type != SubDirectory:
        raise ValueError("HashFile_Obj: Mismatch File type (last part of filename) vs subdirectory " + FilePath)

    if Type == "Source":
        MetaPathPre, MetaDirectory = os.path.split(MetaPath)
        FirstUnderscoreIndex = MetaDirectory.find("_")
        if (FirstUnderscoreIndex < 0): #not found
            raise ValueError("HashFile_Obj: DataPath for Source Hashfile not determined " + FilePath)
        DataPath = os.path.join(MetaPathPre,MetaDirectory[FirstUnderscoreIndex+1:])
        if not os.path.isdir(DataPath):
            raise ValueError("HashFile_Obj: DataPath according to FilePath is not an existing source directory: " + DataPath)
    if Type == "Backup":
        DataPath = MetaPath
    if Type == "Master":
        Comment = os.path.abspath(Comment)
        DataPath = os.path.abspath(Comment)
        Comment_Path_Remote, Comment_Type = os.path.split(DataPath)
        if (Comment_Type != "Backup"):
            raise ValueError("HashFile_Obj: Master_HashFile: Subdirectory of comment is not Backup: " + Comment_Type)
        if not os.path.isdir(DataPath):
            raise ValueError("HashFile_Obj: Master_HashFile: Comment is not an existing directory: " + DataPath)
    if Type == "Temp":
        Comment = os.path.abspath(Comment)
        DataPath = os.path.abspath(Comment)

    FilePathWorking = FilePath
    if Type in ["Source", "Backup", "Master"]:
        FilePathWorking = os.path.join(Log.TempPath, Filename)

    return HashFile(FilePath=FilePathWorking, FilePathStore=FilePath, Type=Type, Name=Name, Timestamp=Timestamp, Comment=Comment, DataPath=DataPath, MetaPath=MetaPath)

def HashFile_Obj_Op(HashFile_Obj, Operation):
    if (HashFile_Obj.Type == "Temp"): # Do nothing
        return
    if Operation == "Loading":
        Src = HashFile_Obj.FilePathStore
        Dst = HashFile_Obj.FilePath
    elif Operation == "Storing":
        Dst = HashFile_Obj.FilePathStore
        Src = HashFile_Obj.FilePath
    else:
        raise ValueError("HashFile_Obj_Op unknown operation: "+Operation)
    Log.info(Operation + " " + Src + "\n     to " + Dst)
    try:
        shutil.copy(Src, Dst)                                           # Try to copy file metadata...
    except OSError as e:
        if "copymode" not in traceback.format_tb(e.__traceback__)[1]:   # ... but ignore issues with metadata
            raise e
    if Operation == "Storing":
        if CalcHash(Src) != CalcHash(Dst):
            raise ValueError("HashFile_Obj_Op Hash of stored file mismatch: "+Dst)

def Create_Empty_HashFile(HashFile_Path):
    Type = os.path.split(os.path.abspath(HashFile_Path))[1]
    if Type not in ["Backup", "Source"]:
        raise ValueError("Create_Empty_HashFile: Type not in [Backup, Source]: " + Type)
    FilePath = os.path.join( HashFile_Path, Timestamp_cls.Zero() ) + "_Empty_" + Type + C_Hash.FileExtension
    Log.info("Create_Empty_HashFile: " + FilePath)
    HF1 = HashFile_Obj(FilePath, "") # Do some checking
    with open(HF1.FilePath, "w") as File_Handle:
        Comment_cls.Write(File_Handle, HF1.Comment)
    HashFile_Obj_Op(HF1, "Storing")
    return HF1    
    
def Create_HashFile(HashFile_Path, HashFile_NameWoType, Comment):
    MetaPath, Type = os.path.split(os.path.abspath(HashFile_Path))
    if (Type == "Source"):
        Timestamp = Timestamp_cls.Create()
        FilePath =      os.path.join(MetaPath,"Source",Timestamp+"_"+HashFile_NameWoType+"_"+Type) + C_Hash.FileExtension
    elif (Type in ["Master", "Temp"]):
        FilePath =      os.path.join(MetaPath,Type,HashFile_NameWoType+"_"+Type) + C_Hash.FileExtension
    else:
        raise ValueError("Create_HashFile: Type not in [Source, Master, Temp]: "+Type, " ",HashFile_Path)

    HF1 = HashFile_Obj(FilePath, ' '.join(Comment.replace("\n", "").split()) ) # Clean up the string
    Create_HashFile_FromFiles(HF1) # No Loading operation

    PrintDiff_Summary = Check_HashFile_Obj(HF1, "dcn")
    if (PrintDiff_Summary["u"] != PrintDiff_Summary["Total"]):
        raise ValueError("Unexpected results of Check_HashFile_Obj")
    HashFile_Obj_Op(HF1, "Storing")

def Compare_HashFiles(Old_HashFile_FilePath, New_HashFile_FilePath, Printouts):
    HashFile_Old = HashFile_Obj(Old_HashFile_FilePath)
    HashFile_New = HashFile_Obj(New_HashFile_FilePath)
    HashFile_Obj_Op(HashFile_Old, "Loading")
    HashFile_Obj_Op(HashFile_New, "Loading")
    PrintDiff = PrintDiff_cls(Printouts)
    Compare_HashFiles_Obj(HashFile_Old, HashFile_New, PrintDiff.Callback)
    PrintDiff.Summary()


def Compare_HashFiles_To_HashFile(HashFile_Old, HashFile_New, HashFile_Output, Printout):
    with open(HashFile_Output.FilePath, "w") as File_Handle:
        Comment_cls.Write(File_Handle, HashFile_New.DataPath)
        PrintDiff = PrintDiff_cls(Printout,File_Handle)
        Compare_HashFiles_Obj(HashFile_Old, HashFile_New, PrintDiff.Callback_File)
    PrintDiff.Summary()
  

def Check_HashFile(HashFile_FilePath, Printouts):
    HF1 = HashFile_Obj(HashFile_FilePath)
    HashFile_Obj_Op(HF1, "Loading")
    Check_HashFile_Obj(HF1, Printouts)

def Create_Project(Path_Local, Path_Remote, MasterName):
    Log.info("Starting: Create_Project", +1)
    Paths = {\
    "[Path_Local]/Source ": os.path.abspath(os.path.join(Path_Local, "Source")),
    "[Path_Local]/Master ": os.path.abspath(os.path.join(Path_Local, "Master")),
    "[Path_Remote]/Backup": os.path.abspath(os.path.join(Path_Remote, "Backup"))}
    for k in Paths:
        Log.info(k + ": " + Paths[k])
        os.makedirs(Paths[k], exist_ok=False)
    HF1 = Create_Empty_HashFile(Paths["[Path_Local]/Source "])
    Log.info("[Path_SourceData]   : " + HF1.DataPath)
    Create_Empty_HashFile(Paths["[Path_Remote]/Backup"])
    Create_HashFile(Paths["[Path_Local]/Master "], MasterName, Paths["[Path_Remote]/Backup"])
    Log.info("Finished: Create_Project", -1)
    

if (__name__ == "__main__"):
    Functions = [Create_Project, Create_HashFile, Create_Backup, Compare_HashFiles, Check_HashFile, Copy_From_HashFile, Create_Empty_HashFile]
    if (len(sys.argv) == 1):
        print(C_HeaderA)
        print("\nFunctions and their arguments:")
        for k in Functions:
            print(" ", k.__name__, k.__code__.co_varnames[:k.__code__.co_argcount])
        print("See lroBkp.md for details")
    else:
        Log = Log_cls("lroBkp.log")
        Log.info("TempPath: " + Log.TempPath)
        Log.info("Call_Start: " + ' '.join(sys.argv[1:]), 1)
        if sys.argv[1] not in [k.__name__ for k in Functions]:
            raise ValueError("Unknown function: " + sys.argv[1] + ". Call program without arguments to print out available functions.")
        globals()[sys.argv[1]](*sys.argv[2:])
        Log.info("Call_Done: " + ' '.join(sys.argv[1:]), -1)
