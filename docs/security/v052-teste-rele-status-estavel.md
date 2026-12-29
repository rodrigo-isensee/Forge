---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-teste-rele-status-estavel
commit: 32c5be2ed42fdb2a08b81e9aec49d74c4ba87d1a
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, o vizinho de caminho fundo não derruba os testes da limpeza (E900.635, PR 1934)

**Veredito:** aprovado, sem achado no diff.

afrouxamento real: não. Contra a develop (base a6db72eb6), só mudam apoio de teste, testes, spec de mutação e fragmento de changelog. A ferramenta é a mesma, nenhuma asserção saiu, e o caso do caminho longo demais, que não tinha teste próprio, passa a ter.

Gatilhos: nenhum.

- ci: 32c5be2ed42fdb2a08b81e9aec49d74c4ba87d1a verde

## Achados

## Sondas

## Respostas do brief
1. **É só apoio de teste: sim.** O diff não toca `bin/`, `hooks/`, `scripts/` nem `.github/`, e o apoio só é carregado por módulos de `tests/`. A ferramenta segue segurando a cópia quando não consegue ler um processo (`bin/forge-copia:1922-1923`), agora com prova em `fd`, `cwd` e `root` (`tests/test_forge_copia_em_uso.py:161-169`).
2. **O apoio não cega os testes.** Ele troca o erro só naquela leitura e só sob `/proc/` (`tests/proc_legivel.py:21-26`); as outras leituras do mesmo processo ainda contam. Na sonda, o processo dentro da cópia com ao menos um caminho de tamanho normal foi visto nos três casos rodados. Só fica fora da conta do teste o processo em que todo caminho que aponta para a cópia passa de 4096 bytes, o mesmo tratamento que a leitura negada já tinha. Nenhum teste depende desse caso: os que põem um processo dentro da cópia usam a raiz dela ou uma subpasta rasa.
3. **Erro de outro tipo segue como veio**, também no `/proc`, com teste próprio (`tests/test_forge_copia_em_uso.py:188-194`).
4. **Afrouxamento real: não**, pelo motivo do topo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, da conferência de uso da ferramenta e dos testes que a exercitam; `tests/test_forge_copia_em_uso.py` (12 testes, `OK`) e `tests/test_forge_copia_rele_status.py` (14 testes, `OK`); uma sonda de cinco casos, só de leitura, em pasta temporária; o CI do head (run 52443441287). A suíte e a mutação não rodaram aqui: vale o CI.
