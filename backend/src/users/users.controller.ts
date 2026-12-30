import { Controller, Get, Param, Post, Patch, Delete, Body, UseGuards } from '@nestjs/common';
import { UsersService } from './users.service.js';
import { CreateUserDto } from './dto/create-user.dto.js';
import { UpdateUserDto } from './dto/update-user.dto.js';
import { JwtAuthGuard } from '../auth/jwt-auth.guard.js';
import { RolesGuard } from '../auth/roles.guard.js';
import { Roles } from '../auth/roles.decorator.js';
import type { UserEntity } from './user.entity.js';

@Controller('users')
export class UsersController {
  constructor(private readonly usersService: UsersService) {}

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff')
  @Get()
  async findAll(): Promise<Omit<UserEntity, 'passwordHash'>[]> {
    return this.usersService.findAll();
  }

  // Public read by ID (passwordHash stripped) so QR ticket boarding passes can show passenger name
  @Get(':id')
  async findOne(@Param('id') id: string): Promise<Omit<UserEntity, 'passwordHash'>> {
    return this.usersService.findOne(id);
  }

  // Public signup: ALWAYS forces passenger role regardless of payload
  @Post()
  async create(@Body() createUserDto: CreateUserDto): Promise<Omit<UserEntity, 'passwordHash'>> {
    return this.usersService.create({
      ...createUserDto,
      role: 'passenger',
    });
  }

  // Admin-only endpoint for creating driver, staff, or admin accounts
  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin')
  @Post('staff')
  async createStaff(@Body() createUserDto: CreateUserDto): Promise<Omit<UserEntity, 'passwordHash'>> {
    return this.usersService.create(createUserDto);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin')
  @Patch(':id')
  async update(
    @Param('id') id: string,
    @Body() updateUserDto: UpdateUserDto,
  ): Promise<Omit<UserEntity, 'passwordHash'>> {
    return this.usersService.update(id, updateUserDto);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin')
  @Delete(':id')
  async remove(@Param('id') id: string): Promise<{ message: string }> {
    return this.usersService.remove(id);
  }
}
