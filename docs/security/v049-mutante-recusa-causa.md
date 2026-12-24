---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-recusa-causa
commit: 8dc1a9d34dd970f256a7091f4f35028098cb0ab0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049, PR 1712 (E1.3622), etapa E1.3781

- ci: 8dc1a9d34dd970f256a7091f4f35028098cb0ab0 verde

## Gatilhos
Gatilhos: nenhum

O diff não toca `hooks/`, `docs/regras/`, `.github/`, `tests/catraca.py` nem `tests/config.json`; o parecer foi pedido pelo brief.

## Parecer
Aprovado, sem achados.

**A recusa continua recusando nos mesmos casos, mudando só o conselho?** Sim. Em `teto_sem_vez` (`bin/forge-mutante:1930`), a medida, o piso, o teto e a condição `carga / nproc >= teto or memoria < piso` são os da base. Dentro dela o retorno é sempre um texto não vazio, então a `main` (`bin/forge-mutante:2063`) segue saindo com 2 antes de rodar. Os caminhos que deixam seguir (com folga ou sem medida) não mudaram. As causas citadas também são as mesmas; muda só o fim da frase, por causa.

**A mensagem mostra algo que não devia?** Não. Os conselhos são frases fixas; o único valor novo neles é o piso de memória, constante do código que a causa já mostrava. Não entra caminho, nome de processo, variável de ambiente, segredo nem dado pessoal. O texto vindo do semáforo é o mesmo da base.

**Quem lê a mensagem continua a reconhecer a recusa?** Sim. `linha_de_recusa` (`scripts/placar-mutacao.py:96`) procura o prefixo e o trecho `Nada foi executado; tente de novo`, que seguem na mesma linha. O corte em 200 caracteres encurta só o texto do placar, não a contagem de recusadas, e o PR já o declara.

**Mutantes ajustados:** em `tests/mutantes/v049-mutante-semaforo-real.json`, os dois mutantes alterados mantêm a guarda e o teste citado; só o trecho acompanha a fonte. A mutação das duas specs do diff está verde no CI.

**Afrouxamento real: não.** Nenhuma recusa virou aviso, nenhum teto ou código de saída mudou, e nenhuma asserção anterior foi retirada dos testes.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do diff, de `bin/forge-mutante` (da medida à saída) e de `scripts/placar-mutacao.py`. Executei só `tests/test_forge_mutante_teto.py` e `tests/test_placar_recusa_folga.py`: 30 testes, OK. Suíte, mutação e instalação: pelo CI do commit revisado. Lacuna: `gitleaks` não está no PATH; li o diff à mão e não há segredo.
