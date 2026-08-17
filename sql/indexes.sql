-- For faster lookups on common query patterns
CREATE INDEX idx_rides_pickup_datetime ON Rides(pickup_datetime);
CREATE INDEX idx_rides_dropoff_datetime ON Rides(dropoff_datetime);
CREATE INDEX idx_rides_vendor_id ON Rides(vendor_id);
CREATE INDEX idx_rides_pu_location ON Rides(pu_location_id);
CREATE INDEX idx_rides_do_location ON Rides(do_location_id);
CREATE INDEX idx_payments_ride_id ON Payments(ride_id);
CREATE INDEX idx_payments_payment_type ON Payments(payment_type);

-- Composite index for time-range queries
CREATE INDEX idx_rides_pickup_location_time ON Rides(pu_location_id, pickup_datetime);