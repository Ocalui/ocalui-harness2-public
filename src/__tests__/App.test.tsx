import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import rawRound from '../../public/data/harness2-round.json';
import { App } from '../App';
import { HarnessRoundBundleSchema } from '../schema';

describe('Harness² Lab Interactive Spatial Portfolio', () => {
  it('validates the Python-generated round bundle and shared CV SHA-256 across all 3 tenets', () => {
    const parsed = HarnessRoundBundleSchema.parse(rawRound);
    expect(parsed.cv_base_sha256).toHaveLength(64);
    expect(parsed.tenets.creative.cv_base_sha256).toBe(parsed.cv_base_sha256);
    expect(parsed.tenets.quality.cv_base_sha256).toBe(parsed.cv_base_sha256);
    expect(parsed.tenets.operational.cv_base_sha256).toBe(parsed.cv_base_sha256);
  });

  it('renders all 7 frozen subsections in manifest order with zero em-dashes in DOM text', () => {
    const { container } = render(<App />);
    const navButtons = screen.getAllByRole('button').filter((b) => b.classList.contains('band-tab'));
    expect(navButtons.map((b) => b.textContent)).toEqual([
      '01 Philosophyprimary',
      '02 Brandsprimary',
      '03 Portfoliosecondary',
      '04 Experiencesecondary',
      '05 Interestssecondary',
      '06 Transmissionssecondary',
      '07 Contactprimary',
    ]);
    expect(container.textContent).not.toContain('—');
  });

  it('switches tenets, scrubs Base -> Probe -> Composed, toggles ES parity, and opens native dialog', () => {
    const { container } = render(<App />);

    // Switch to Operational tenet
    fireEvent.click(screen.getByRole('button', { name: 'Operational' }));
    expect(screen.getByText(/70->80% market accuracy recovery/i)).toBeInTheDocument();

    // Scrub to Base CV stage: all tenets share identical base headline
    fireEvent.click(screen.getByRole('button', { name: /01 \/\/ Base CV/i }));
    expect(screen.getByText(/Verified cross-disciplinary case archive/i)).toBeInTheDocument();

    // Toggle EN -> ES parity
    fireEvent.click(screen.getByRole('button', { name: /Toggle language EN or ES/i }));
    expect(screen.getByText(/Archivo verificado de casos multidisciplinares/i)).toBeInTheDocument();
    expect(container.textContent).not.toContain('—');

    // Toggle 3D spatial stack -> 2D flat stack
    const stack = screen.getByTestId('layer-stack');
    expect(stack).toHaveAttribute('data-spatial', 'exploded');
    fireEvent.click(screen.getByRole('button', { name: /Espacial 3D L0-L3/i }));
    expect(stack).toHaveAttribute('data-spatial', 'flat');

    // Open native YAML packet dialog
    fireEvent.click(screen.getByRole('button', { name: /Inspeccionar YAML y 8 Componentes/i }));
    expect(screen.getByText(/EVIDENCE_PACKET/i, { selector: 'button' })).toBeInTheDocument();
  });

  it('displays tenet owner hierarchy badge and routes hero View Work / Contact CTAs', () => {
    const { container } = render(<App />);

    expect(screen.getByTestId('tenet-owner-badge')).toHaveTextContent('Tenet Owner: OcaluQA (2x)');

    fireEvent.click(screen.getByRole('button', { name: 'Operational' }));
    expect(screen.getByTestId('tenet-owner-badge')).toHaveTextContent('Tenet Owner: OcaluiOps (2x)');

    fireEvent.click(screen.getByRole('button', { name: 'Creative' }));
    expect(screen.getByTestId('tenet-owner-badge')).toHaveTextContent('Tenet Owner: OcaluiCrea (2x)');

    fireEvent.click(screen.getByRole('button', { name: 'Contact' }));
    expect(screen.getByText(/07 Contact \/\/ 03 \/\/ Composed Harness/i)).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'View Work' }));
    expect(screen.getByText(/03 Portfolio \/\/ 03 \/\/ Composed Harness/i)).toBeInTheDocument();
    expect(container.textContent).not.toContain('—');
  });

  it('tracks zero-PII visitor proof XP to 100/100 and displays real creator stats', () => {
    const { container } = render(<App />);

    const bar = screen.getByTestId('visitor-gamification-bar');
    expect(bar).toHaveTextContent('0 / 100 XP (0 / 4)');
    expect(bar).toHaveTextContent(`Creator Loop: ${rawRound.creator_stats.xp} XP`);

    fireEvent.click(screen.getByRole('button', { name: 'Creative' }));
    fireEvent.click(screen.getByRole('button', { name: 'Operational' }));
    fireEvent.click(screen.getByRole('button', { name: /01 \/\/ Base CV/i }));
    fireEvent.click(screen.getByRole('button', { name: /02 \/\/ Candidate Probe/i }));
    fireEvent.click(screen.getByRole('button', { name: /Toggle language EN or ES/i }));
    fireEvent.click(screen.getByRole('button', { name: /Inspeccionar YAML y 8 Componentes/i }));

    expect(bar).toHaveTextContent('100 / 100 XP (4 / 4)');
    expect(container.textContent).not.toContain('—');
  });
});
