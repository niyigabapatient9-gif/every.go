import { IsIn, IsNotEmpty, IsNumber, IsOptional, IsString, Min } from 'class-validator';

export class CreateScheduleDto {
  @IsString()
  @IsNotEmpty()
  routeId!: string;

  @IsOptional()
  @IsString()
  busId?: string;

  @IsOptional()
  @IsString()
  driverId?: string;

  @IsString()
  @IsNotEmpty()
  busNumber!: string;

  @IsOptional()
  @IsString()
  departureDate?: string;

  @IsString()
  @IsNotEmpty()
  departureTime!: string;

  @IsOptional()
  @IsIn(['Right Now', 'Today', 'Upcoming'])
  timing?: 'Right Now' | 'Today' | 'Upcoming';

  @IsOptional()
  @IsIn(['Published', 'In progress', 'Completed'])
  status?: 'Published' | 'In progress' | 'Completed';

  @IsNumber()
  @Min(1)
  totalSeats!: number;
}
