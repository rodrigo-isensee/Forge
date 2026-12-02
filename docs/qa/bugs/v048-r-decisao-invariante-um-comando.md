# R-DECISAO perdeu o trecho protegido "um comando, um efeito"

- Severidade: alta (bateria vermelha no head; o merge não passa)
- Responsável sugerido: autor do grupo B
- Ambiente: head c43227bc, `python3 -m unittest tests.test_forge.RegrasInviolaveis`
- Passos: rodar o comando acima.
- Esperado: o trecho `um comando, um efeito` de `docs/regras/R-DECISAO.md` segue presente (`invariantes` de `tests/config.json`).
- Obtido: `test_trechos_obrigatorios (arquivo='docs/regras/R-DECISAO.md', trecho='um comando, um efeito')`: Regex didn't match. A reescrita do complemento "Aguardando o dono" (E14.1411) deixou "Um comando, um efeito" com maiúscula.
- Evidência: job `suíte (python 3.12, parte 3/10)` do run 46938413427 (head c43227bc) falhou nesse teste; `bateria` falhou em consequência.
- Correção: manter "um comando, um efeito" em minúscula (ou ajustar o invariante com destaque no PR, se o afrouxamento for intencional).
