import { IsEmail, IsNotEmpty, IsString, IsIn, MinLength } from 'class-validator';

export class CreateUserDto {
  @IsEmail()
  email!: string;

  @IsString()
  @IsNotEmpty()
  name!: string;

  @IsString()
  @MinLength(6)
  password!: string;

  @IsIn(['passenger', 'driver', 'admin'])
  role!: 'passenger' | 'driver' | 'admin';
}
