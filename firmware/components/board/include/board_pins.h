/* Gerado por tools/pinout.py a partir de hardware/pinout.yaml. Não edite à mão. */
#pragma once

/* ESP32-S3-DevKitC-1 (N8R8) */

#define PIN_I2C_SDA             8  /* I2C dos 3 VL53L0X */
#define PIN_I2C_SCL             9  /* I2C dos 3 VL53L0X */
#define PIN_TOF_XSHUT_FRONT    10  /* XSHUT do ToF 0 graus */
#define PIN_TOF_XSHUT_LEFT     11  /* XSHUT do ToF -45 graus */
#define PIN_TOF_XSHUT_RIGHT    12  /* XSHUT do ToF +45 graus */
#define PIN_MOTOR_L_IN1         4  /* DRV8833 AIN1 (PWM LEDC) */
#define PIN_MOTOR_L_IN2         5  /* DRV8833 AIN2 (PWM LEDC) */
#define PIN_MOTOR_R_IN1         6  /* DRV8833 BIN1 (PWM LEDC) */
#define PIN_MOTOR_R_IN2         7  /* DRV8833 BIN2 (PWM LEDC) */
#define PIN_ENC_L_A            15  /* encoder esquerdo A (PCNT) */
#define PIN_ENC_L_B            16  /* encoder esquerdo B (PCNT) */
#define PIN_ENC_R_A            17  /* encoder direito A (PCNT) */
#define PIN_ENC_R_B            18  /* encoder direito B (PCNT) */
#define PIN_BUMPER_L           14  /* microchave esquerda */
#define PIN_BUMPER_R           21  /* microchave direita */
#define PIN_BAT_ADC             1  /* tensão da bateria via divisor 1:2 */
#define PIN_STATUS_LED         48  /* LED RGB da placa (GPIO38 na revisão v1.1 da DevKitC-1) */
