---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-atalho-base
commit: 357ddab3fb989661df97d9755319a7d98b6f32af
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-16
---
# Review de devops: v049-copia-atalho-base (PR 1556, E1.2484)

## Achados
- A1 (recomendado) scripts/jarvis:81 · o `timeout 120` manda TERM só ao python da forge-copia; um git filho pode sobreviver ao corte. Use `timeout -k 5 120`; o teto próprio da forge-copia (600 s) limita o resto.
- A2 (recomendado) scripts/jarvis:66 · a medição do fsck com carga abaixo de 3,0 segue aberta (carga 8,3 agora); registre-a como condição do PR da homolog.

## Detalhes
Aprovado, sem bloqueante. Mudança em `scripts/jarvis`, `README.md`, `bin/forge-testes` (mapa) e testes; nenhum arquivo de `.github/`, container ou IaC.

- Tempo da abertura: `teto_base=120` com `timeout` por fora de `python3 -I bin/forge-copia base --atualizar`; rc 124 vira aviso com os segundos e a sessão abre; outro rc também só avisa (última linha do registro). Nunca bloqueia a abertura. A estimativa do desenho é de 20 a 60 s na criação e só `fetch` depois.
- Uma vez por abertura: roda só quando não há sessão tmux aberta, e a reentrada no tmux leva `FORGE_ABERTURA_FEITA=1`, então reanexar não repete.
- Log: `${XDG_STATE_HOME:-~/.local/state}/forge/base-na-abertura-<projeto>.log`, nome saneado, sobrescrito a cada abertura (não cresce); a linha da tela traz os segundos e o caminho.
- `FORGE_BASE=0` desliga; valor fora de 0 ou 1 recusa com rc 2 antes de qualquer ação.
- Guardas: não roda no Forge (cabe ao jarvis-forge), nem sem `.forge/config.json`, nem fora da raiz do git; forge-copia sem `--atualizar` avisa e segue; a chamada é do plugin, não do work tree.
- Custo e segurança: sem CI novo, sem serviço pago (`R-CUSTO`); sem segredo no log (a saída da forge-copia é gravada, não eco de credencial; o ajudante de credencial é a E1.2460/O1, fora deste PR).
- Verificado: `tests/test_jarvis_base_abertura.py` 15 testes OK na cópia; `shellcheck scripts/jarvis` limpo; CI do PR no head 357ddab3: suíte 1 a 10, bateria 3.14, mutação, catraca e instalação verdes. `actionlint` e `zizmor` não se aplicam (sem workflow).
- Medição do fsck (`git fsck --full --no-dangling` numa base nua do projeto node-react e o `--atualizar` inteiro): não feita, pois a carga é 8,33 (limite 3,0). Fica para antes do PR da homolog, como o desenho manda; regra do número: até 90 s o teto de 120 s fica.

## Custo e rollback
Sem minutos de CI novos além da suíte do PR; sem recurso novo. Rollback: reverter o commit, ou `FORGE_BASE=0` por usuário sem tocar no código.
