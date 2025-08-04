#
# objecttier
# Builds objects from data retrieved through the data tier.
#
# Original author:
#   Ellen Kidane
#
import datatier      # Do NOT import other modules!!!

########################################################
#
# Intersection:
#
# Constructor(...)
# Properties:
#   Intersection_ID: int
#   Intersection_Name: string
#   Num_Red_Cameras: int
#   Num_Speed_Cameras: int
#
class Intersection:
   #constructor
   def __init__(self, Intersection_ID, Intersection_Name, Num_Red_Cameras, Num_Speed_Cameras):
      self._Intersection_ID = Intersection_ID
      self._Intersection_Name = Intersection_Name
      self._Num_Red_Cameras = Num_Red_Cameras
      self._Num_Speed_Cameras = Num_Speed_Cameras

   #Properties
   @property
   def Intersection_ID(self):
      return self._Intersection_ID
   
   @property
   def Intersection_Name(self):
      return self._Intersection_Name

   @property
   def Num_Red_Cameras(self):
      return self._Num_Red_Cameras
   
   @property
   def Num_Speed_Cameras(self):
      return self._Num_Speed_Cameras
   #pass


########################################################
#
# Camera:
#
# Constructor(...)
# Properties:
#   Camera_ID: int
#   Type: string
#   Address: string
#   Latitude: float
#   Longitude: float
#   Num_Violations: int
#
class Camera:
   #constructor
   def __init__(self, Camera_ID, Type, Address, Latitude, Longitude, Num_Violations):
      self._Camera_ID = Camera_ID
      self._Type = Type
      self._Address = Address
      self._Latitude = Latitude
      self._Longitude = Longitude
      self._Num_Violations = Num_Violations

   #Properties: 
   @property
   def Camera_ID(self):
      return self._Camera_ID
   
   @property
   def Type(self):
      return self._Type

   @property
   def Address(self):
      return self._Address
   
   @property
   def Latitude(self):
      return self._Latitude
   
   @property
   def Longitude(self):
      return self._Longitude

   @property
   def Num_Violations(self):
      return self._Num_Violations


####################################################################
#
# get_intersections:
#
# gets and returns all intersections whose name are "like"
# the pattern. Patterns are based on SQL, which allow
# the _ and % wildcards. Pass "%" to get all intersections.
#
# Returns: list of intersections in ascending order by name;
#          returns None if an error occurs.
#
def get_intersections(dbConn, pattern):
   # This query returns all intersectios that are similar to the users input(wildcards are allowed). It will return the
   # intersection id, intersection name, the count of the distinct camera ids of red light cameras, and the count of the distinct 
   # camera ids of speed cameras
    intersections = """
    SELECT 
        Intersections.Intersection_ID,
        Intersections.Intersection,
        COUNT(DISTINCT RedCameras.Camera_ID) as red_cameras,
        COUNT(DISTINCT SpeedCameras.Camera_ID) as speed_cameras
    FROM
        Intersections 
    LEFT JOIN RedCameras ON Intersections.Intersection_ID = RedCameras.Intersection_ID
    LEFT JOIN SpeedCameras ON Intersections.Intersection_ID = SpeedCameras.Intersection_ID
    WHERE
        Intersections.Intersection LIKE ?
    GROUP BY
        Intersections.Intersection_ID,
        Intersections.Intersection
    ORDER BY
        Intersections.Intersection
    """
   #retrieve the data
    rows = datatier.select_n_rows(dbConn, intersections, [pattern])
   # if nothing is found, return an empty list
    if rows is None:
        return []
   # return the object and store the values found in the query
    else:
        return [Intersection(row[0], row[1], row[2], row[3]) for row in rows]

####################################################################
#
# get_cameras:
#
# gets and returns all cameras at a given intersection; the 
# given intersection name must match exactly (no wildcards).
# If there is no match, an empty list is returned.
#
# Returns: a list of cameras in ascending order by ID,
#          first red cameras and then speed cameras;
#          returns None if an error occurs.
#
def get_cameras(dbConn, name):
   # this query returns all of the red light camera information at the specific intersection provided by the user
   # It returns the camera id, the type of camera(specified by us to know what kind of camera), address of camera,
   # latitude, and longitude. These will be later stored in a Camera object and stored in a list of all Cameras
   red_cam_query = """
   SELECT 
      RedCameras.Camera_ID,
      'Red',
      RedCameras.Address,
      RedCameras.Latitude,
      RedCameras.Longitude
   FROM
      RedCameras
   JOIN
      Intersections ON RedCameras.Intersection_ID = Intersections.Intersection_ID
   WHERE
      Intersections.Intersection = ?
   ORDER BY
      RedCameras.Camera_ID
   """
   
   # select the data from the query
   red_cams_data = datatier.select_n_rows(dbConn, red_cam_query, [name])
   
   #if nothing is found, return an empty list
   if red_cams_data is None:
      return []


   # this query returns all of the speed camera information at a specific intersection
   # provided by the user. It returns the camera id, camera type(specified by us to know that it is a speed camera),
   # the address of the camera, the latitude, and the longitude. These will be later stored in the Camera object
   speed_cam_query = """
   SELECT 
      SpeedCameras.Camera_ID,
      'Speed',
      SpeedCameras.Address,
      SpeedCameras.Latitude,
      SpeedCameras.Longitude
   FROM
      SpeedCameras
   JOIN
      Intersections ON SpeedCameras.Intersection_ID = Intersections.Intersection_ID
   WHERE
      Intersections.Intersection = ?
   ORDER BY
      SpeedCameras.Camera_ID
   """
   
   # select the data from the query
   speed_cam_data = datatier.select_n_rows(dbConn, speed_cam_query, [name])

   # if nothing is found, return an empty list
   if speed_cam_data is None:
      return []
   
   #create a camera list(we will use this to store all of the Camera objects)
   cameras = []

   # Loop through the data from red cameras and then store it into the camera list(if it exists)
   for cam in red_cams_data:
      camera_id, camera_type, address, lat, longitude = cam
      # we need another query to find the number of violations at the red light camera
      # if the number of violations is null in the database, then replace it with the value of 0
      red_violation_query = "SELECT IFNULL(SUM(Num_Violations), 0) FROM RedViolations WHERE Camera_ID = ?"
      # get the results from the query
      rv_result = datatier.select_one_row(dbConn, red_violation_query, [camera_id])
      num_violations = rv_result[0] if rv_result else 0
      cameras.append(Camera(camera_id, camera_type, address, lat, longitude, num_violations))
   
   # Loop through the data from speed cameras and then store it into the camera list(if it exists)
   for cam in speed_cam_data:
      camera_id, camera_type, address, lat, longitude = cam
      
      # we need another query to find the number of violations at the speed camera
      # if the number of violations is null in the database, then replace it with the value of 0
      speed_violation_query = "SELECT IFNULL(SUM(Num_Violations), 0) FROM SpeedViolations WHERE Camera_ID = ?"
      
      # get the results from the query
      sv_result = datatier.select_one_row(dbConn, speed_violation_query, [camera_id])
      num_violations = sv_result[0] if sv_result else 0
      cameras.append(Camera(camera_id, camera_type, address, lat, longitude, num_violations))
  
   #return the list
   return cameras
