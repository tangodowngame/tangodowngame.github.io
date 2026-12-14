///usr/bin/env jbang "$0" "$@" ; exit $?
//DEPS com.github.weisj:jsvg:2.2.0

import com.github.weisj.jsvg.parser.SVGLoader;
import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.File;
import java.nio.file.Path;
import javax.imageio.ImageIO;

/**
 * Lays an SVG overlay over a crop of a screenshot and writes the result as a PNG.
 *
 * <p>Usage: jbang tools/ItchBanner.java shot.jpg overlay.svg out.png width height cropX cropY cropW cropH destX
 *
 * <p>The crop of the shot is scaled to the banner's height and drawn from destX to the right
 * edge; the overlay is drawn over the whole banner. tools/itch-banner.py drives it. Written in
 * Java because headless Chrome is blocked on the owner's Mac and JSVG is the renderer the game
 * already uses.
 */
public class ItchBanner {
  public static void main(String[] args) throws Exception {
    System.setProperty("java.awt.headless", "true");
    var shot = ImageIO.read(new File(args[0]));
    var overlay = new SVGLoader().load(Path.of(args[1]).toUri().toURL());
    int w = Integer.parseInt(args[3]), h = Integer.parseInt(args[4]);
    int cx = Integer.parseInt(args[5]), cy = Integer.parseInt(args[6]);
    int cw = Integer.parseInt(args[7]), ch = Integer.parseInt(args[8]);
    int dx = Integer.parseInt(args[9]);

    var out = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
    Graphics2D g = out.createGraphics();
    g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BICUBIC);
    g.setRenderingHint(RenderingHints.KEY_RENDERING, RenderingHints.VALUE_RENDER_QUALITY);
    g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
    g.setColor(new Color(0x030E11));
    g.fillRect(0, 0, w, h);
    g.drawImage(shot, dx, 0, w, h, cx, cy, cx + cw, cy + ch, null);
    overlay.render(null, g);
    g.dispose();
    ImageIO.write(out, "png", new File(args[2]));
  }
}
