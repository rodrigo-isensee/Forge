---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-causa-do-cgroup
commit: da2510b061c0128cf19e7e22cb69c65f54ac4ab2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049, PR 1692 (E1.3532), etapa E1.3565

- ci: da2510b061c0128cf19e7e22cb69c65f54ac4ab2 verde

## Gatilhos
Gatilhos: nenhum

O diff não toca `hooks/`, `docs/regras/`, `.github/`, `tests/catraca.py` nem `tests/config.json`; o parecer foi pedido pelo brief.

## Parecer
Aprovado, sem achados.

**A recusa por carga continua recusando nos mesmos casos?** Sim. Em `teto_sem_vez` (`bin/forge-mutante:1930`), a medida, o piso, o teto e a condição `carga / nproc >= teto or memoria < piso` são os da base; `carga_do_cgroup` (`bin/forge-mutante:1920`) só escolhe o texto da CPU. Os casos: estrangulada recusa; estrangulada abaixo do teto segue, como antes; sem cgroup ou com `memory.max` igual a `max`, vale o load; só memória curta recusa sem citar CPU.

**Falha da função nova libera a rodada?** Não. Hook sem a função de limites cai no texto antigo. Outra exceção nela, que exigiria o arquivo do cgroup mudar entre as duas leituras, interrompe a execução antes da rodada: falha fechada. Se a segunda leitura divergir da primeira sem erro, só o texto muda.

**Algum valor lido do cgroup chega cru à saída?** Não. O texto da CPU é uma de duas frases fixas. A memória sai como número já convertido, com uma casa decimal; o conteúdo de `memory.max`, `memory.stat` e `cpu.stat` passa por conversão a inteiro, e o que não converte vira "sem medida" ou a medida do hook. Não há caminho do cgroup, segredo nem dado pessoal na mensagem.

**Variáveis de teste (`FORGE_PROC`, `FORGE_CGROUP`):** já substituíam a medida na base; a mudança não lhes dá efeito novo no veredito.

**Afrouxamento real: não.** Nenhuma recusa virou aviso, nenhum teto mudou, e as asserções alteradas nos testes ficaram mais estritas.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do diff, de `hooks/agentes.py` (`limites_do_cgroup`, `aperto_da_cpu`, `medir`) e de `bin/forge_apoio_testes.py`. Executei só `tests/test_forge_mutante_teto.py`: 18 testes, OK. Suíte, mutação e instalação: pelo CI do commit revisado. Lacuna: `gitleaks` não está no PATH; li o diff à mão e não há segredo.
