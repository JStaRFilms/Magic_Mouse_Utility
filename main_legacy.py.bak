import time
import logging
import sys
from src.driver import MagicMouseDriver
from src.decoder import TouchDecoder
from src.input_control import InputController

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)

def main():
    logger = logging.getLogger("Main")
    driver = MagicMouseDriver()
    decoder = TouchDecoder()
    controller = InputController()

    logger.info("OpenMagic Started based on MUS requirements.")
    logger.info("FR-001: Device Discovery Init...")
    logger.info("FR-002: Magic Byte Ready...")

    while True:
        # Connection Loop
        if not driver.connected:
            if driver.connect():
                logger.info("Device Connected & Magic Byte Sent.")
            else:
                time.sleep(2) # Wait before retry
                continue

        # Data Loop
        try:
            data = driver.read_input()
            if data:
                # FR-003: Decode
                state = decoder.decode(data)
                
                # logging raw for debugging initial setup
                # if state and state.get('fingers', 0) > 0:
                #     logger.debug(f"Touch State: {state}")

                # FR-004: Control
                controller.process_touch(state)
            
            # Small sleep to prevent 100% CPU usage if read is non-blocking and returns fast/empty
            # However, hidapi read(blocking) is better if we can use it. 
            # Driver sets non-blocking, so we sleep slightly.
            time.sleep(0.005) 

        except KeyboardInterrupt:
            logger.info("Stopping...")
            break
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            driver.disconnect()
            time.sleep(1)

    driver.disconnect()

if __name__ == "__main__":
    main()
