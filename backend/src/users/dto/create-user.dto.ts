import { IsEmail, IsNotEmpty, IsOptional, IsString, IsIn, MinLength } from 'class-validator';

export class CreateUserDto {
  @IsEmail()
  email!: string;

  @IsString()
  @IsNotEmpty()
  name!: string;

  @IsOptional()
  @IsString()
  phone?: string;

  @IsOptional()
  @IsString()
  city?: string;

  @IsString()
  @MinLength(6)
  password!: string;

  @IsIn(['passenger', 'driver', 'staff', 'admin', 'super_admin'])
  role!: 'passenger' | 'driver' | 'staff' | 'admin' | 'super_admin';
}
