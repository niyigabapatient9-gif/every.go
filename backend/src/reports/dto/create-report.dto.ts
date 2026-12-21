import { IsIn, IsNotEmpty, IsString } from 'class-validator';

export class CreateReportDto {
  @IsString()
  @IsNotEmpty()
  title!: string;

  @IsIn(['financial', 'operational', 'fleet', 'system'])
  type!: 'financial' | 'operational' | 'fleet' | 'system';

  @IsString()
  @IsNotEmpty()
  generatedBy!: string;

  @IsString()
  @IsNotEmpty()
  summary!: string;
}
