import { IsNotEmpty, IsNumber, IsString, Min } from 'class-validator';

export class CreateScheduleDto {
  @IsString()
  @IsNotEmpty()
  routeId!: string;

  @IsString()
  @IsNotEmpty()
  busNumber!: string;

  @IsString()
  @IsNotEmpty()
  departureTime!: string;

  @IsNumber()
  @Min(1)
  totalSeats!: number;
}
