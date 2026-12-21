import { PipeTransform, Injectable, ArgumentMetadata } from '@nestjs/common';

@Injectable()
export class SanitizePipe implements PipeTransform {
  transform(value: any, metadata: ArgumentMetadata) {
    if (value && typeof value === 'object') {
      for (const key of Object.keys(value)) {
        if (typeof value[key] === 'string') {
          // Remove potential SQL injection patterns (e.g. semicolons, sql comments, dangerous keywords)
          value[key] = value[key]
            .replace(/;/g, '')
            .replace(/--/g, '')
            .replace(/\/\*[\s\S]*?\*\//g, '');
        }
      }
    }
    return value;
  }
}
