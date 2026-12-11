---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-folga-anon-estavel
commit: bd9e11afdf7d2c772feb49209fb126d05fb39b5d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (PR 1389, sonda S5 com /proc forjado, E1.1429)

1ª rodada, head bd9e11af. Li o diff inteiro contra a develop (add31a5d): só `tests/test_folga_anon_kernel.py` (a sonda S5) e o fragmento `changelog.d/v049-teste-folga-anon-estavel.md`; nenhum arquivo de produção, hook, workflow ou dependência muda. CI do head pelo `gh pr checks 1389` (run 48602054450, headSha bd9e11af, conclusão success): suíte 1 a 10, instalação, bateria e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: bd9e11afdf7d2c772feb49209fb126d05fb39b5d verde

Teste do delta: `python3 -m unittest tests.test_folga_anon_kernel`, 15 testes OK. Sem suíte nem mutação (brief); a prova de queda do mutante `min`→`max` em `hooks/agentes.py:188` (`64.0 != 3.0`) está na descrição do PR e bate com a leitura abaixo.

## Gatilhos
Gatilhos: teste de controle de admissão por memória (R-TETO-DISPONIBILIDADE), sem mudança de produção

## Achados

## Sondas

## Detalhe dos achados
**O /proc forjado não esconde defeito da medida real.** Em `hooks/agentes.py:180-181`, `FORGE_PROC` só troca a raiz lida e marca `simulado`; o `simulado` só muda o caminho em `limites_do_cgroup` (`:105`) e `aperto_da_cpu` (`:148`) quando `FORGE_CGROUP` está ausente. A sonda define os dois (`tests/test_folga_anon_kernel.py:133`), então percorre exatamente os mesmos ramos de produção com `FORGE_CGROUP`: a leitura de `proc/meminfo` em `:187` e o `min` em `:188`. A única diferença é o conteúdo do arquivo, não o código exercitado.

**A prova ficou mais forte.** Antes: `<= max(antes, depois)` contra o MemAvailable real, que oscila e admitia folga. Agora: pré-condição de que a folga do cgroup forjado é 64 GiB (`:134`, sem o `min` o resultado seria 64) e igualdade exata com 3 GiB (`:136`). Caem o `min` trocado por `max`, a linha `:188` removida, o MemAvailable não lido (a exceção engolida em `:189` deixaria 64) e a conversão de unidade errada (`GB_KB`).

**Observado, sem achado (proporcionalidade).** (1) A sonda nova deixa de exercitar a raiz padrão literal `/proc` de `:180`; é um literal sem lógica, intocado pelo PR, e não há atacante que ganhe com isso. (2) Sem `FORGE_CGROUP` (produção), `:186` não aplica o teto do MemAvailable sobre a folga do cgroup; é desenho anterior a este PR (docstring de `medir`), fora do delta. (3) `aperto_da_cpu` grava o estado de CPU na pasta da máquina durante o teste, como já fazia a versão anterior da sonda; fora do delta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do trecho de produção, o teste do delta e o CI do head. Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem workflow.
