import argparse
import collections
import csv
import json
import glob
import math
import os
import pandas
import re
import requests
import string
import sys
import time
import xml
import ssl

class Bike():
    def __init__(self, baseURL, station_info, station_status):
        # initialize the instance
        self.station_infoURL = baseURL + '/' + station_info
        self.station_statusURL = baseURL + '/' + station_status
        # Fetch data from URLs
        self.station_info_data = requests.get(self.station_infoURL).json()
        self.station_status_data = requests.get(self.station_statusURL).json()

    def total_bikes(self):
        # return the total number of bikes available
        total = 0
        # Loop through all stations in the status data
        for station in self.station_status_data['data']['stations']:
            # Add the number of bikes available at this station to the total
            total += station['num_bikes_available']
        return total

    def total_docks(self):
        # return the total number of docks available
        total = 0
        for station in self.station_status_data['data']['stations']:
            total += station['num_docks_available']
        return total

    def percent_avail(self, station_id):
        # return the percentage of available docks
        for station in self.station_status_data['data']['stations']:
            if int(station_id)==int(station['station_id']):
                num_docks = int(station['num_docks_available'])
                num_bikes = int(station['num_bikes_available'])
                percentage = (num_docks*100//(num_docks+num_bikes))
                return str(percentage) + '%'
        return ""
    
    def closest_stations(self, latitude, longitude):
        # return the station_ids and names of the three closest stations
        temp_list = []
        # Iterate through station information data to get station IDs and coordinates
        for station_info in self.station_info_data['data']['stations']:
            station_id = station_info['station_id']
            station_lat = station_info['lat']
            station_lon = station_info['lon']
            # Find the corresponding status data for the current station
            distance = self.distance(latitude, longitude, station_lat, station_lon)
            # Append a tuple of (distance, station_id, station_name) to a temporary list
            temp_list.append((distance, station_id, station_info['name']))
        # Sort the temporary list of tuples by distance
        temp_list.sort(key=lambda x: x[0])
        # Create the final dictionary from the top 3 tuples
        result_dict = {}
        for item in temp_list[:3]:
            result_dict[item[1]] = item[2]
        return result_dict
            
    def closest_bike(self, latitude, longitude):
        # return the station with available bikes closest to the given coordinates
        temp_list = []
        # Iterate through all stations from the station information data
        for station_info in self.station_info_data['data']['stations']:
            station_id = station_info['station_id']
            station_lat = station_info['lat']
            station_lon = station_info['lon']
            for station_status in self.station_status_data['data']['stations']:
                if int(station_id) == int(station_status['station_id']):
                    if int(station_status['num_bikes_available']) > 0:
                        # Calculate the distance
                        distance = self.distance(latitude, longitude, station_lat, station_lon)
                        # Append a tuple of (distance, station_id, station_name)
                temp_list.append((distance, station_id, station_info['name']))
        # If no stations with available bikes were found, return empty dictionary
        if not temp_list:
            return {}
        # Sort the list of tuples by distance
        temp_list.sort(key=lambda x: x[0])
        # Get the closest station from the sorted list
        closest_station = temp_list[0]
        # Create the final dictionary with a single item
        result_dict = {closest_station[1]: closest_station[2]}
        return result_dict
        
    def station_bike_avail(self, latitude, longitude):
        # return the station id and available bikes that correspond to the station with the given coordinates
        # Iterate through station information data to find the station with the exact coordinates
        for station_info in self.station_info_data['data']['stations']:
            if float(station_info['lat']) == float(latitude) and float(station_info['lon']) == float(longitude):
                station_id = station_info['station_id']
                # Find the corresponding status data for the current station
                for station_status in self.station_status_data['data']['stations']:
                    if int(station_id) == int(station_status['station_id']):
                        num_bikes = station_status['num_bikes_available']
                        return {station_id: num_bikes}
        return {}
        

    def distance(self, lat1, lon1, lat2, lon2):
        p = 0.017453292519943295
        a = 0.5 - math.cos((lat2-lat1)*p)/2 + math.cos(lat1*p)*math.cos(lat2*p) * (1-math.cos((lon2-lon1)*p)) / 2
        return 12742 * math.asin(math.sqrt(a))


# testing and debugging the Bike class

if __name__ == '__main__':
    instance = Bike('http://labrinidis.cs.pitt.edu/cs1656/data', 'station_information.json', 'station_status.json')
    print('------------------total_bikes()-------------------')
    t_bikes = instance.total_bikes()
    print(type(t_bikes))
    print(t_bikes)
    print()

    print('------------------total_docks()-------------------')
    t_docks = instance.total_docks()
    print(type(t_docks))
    print(t_docks)
    print()

    print('-----------------percent_avail()------------------')
    p_avail = instance.percent_avail(342885) # replace with station ID
    print(type(p_avail))
    print(p_avail)
    print()

    print('----------------closest_stations()----------------')
    c_stations = instance.closest_stations(40.444618, -79.954707) # replace with latitude and longitude
    print(type(c_stations))
    print(c_stations)
    print()

    print('-----------------closest_bike()-------------------')
    c_bike = instance.closest_bike(40.444618, -79.954707) # replace with latitude and longitude
    print(type(c_bike))
    print(c_bike)
    print()

    print('---------------station_bike_avail()---------------')
    s_bike_avail = instance.station_bike_avail(40.435887, -79.997102) # replace with exact latitude and longitude of station
    print(type(s_bike_avail))
    print(s_bike_avail)
