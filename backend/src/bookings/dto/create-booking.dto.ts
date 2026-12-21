import { IsIn, IsNotEmpty, IsNumber, IsString, Min } from 'class-validator';

export class CreateBookingDto {
  @IsString()
  @IsNotEmpty()
  userId!: string;

  @IsString()
  @IsNotEmpty()
  scheduleId!: string;

  @IsNumber()
  @Min(1)
  seatNumber!: number;

  @IsNumber()
  @Min(0)
  amountPaid!: number;

  @IsIn(['momo', 'card', 'cash'])
  paymentMethod!: 'momo' | 'card' | 'cash';
}
