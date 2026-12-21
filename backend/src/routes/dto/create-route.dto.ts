import { IsNotEmpty, IsNumber, IsString, Min } from 'class-validator';

export class CreateRouteDto {
  @IsString()
  @IsNotEmpty()
  origin!: string;

  @IsString()
  @IsNotEmpty()
  destination!: string;

  @IsNumber()
  @Min(1)
  distanceKm!: number;

  @IsNumber()
  @Min(1)
  estimatedMinutes!: number;

  @IsNumber()
  @Min(0)
  fareAmount!: number;
}
