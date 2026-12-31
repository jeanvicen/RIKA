// Suzaki NJ — o ninja da Brasa Azul. Entrada: cada arquivo cuida de uma parte e se liga sozinho.
import "./itens.js";
import "./estados.js";
import "./movimento.js";
import "./armas.js";
import "./painel.js";
import { quandoTirar } from "./itens.js";
import { apagaEstados } from "./estados.js";
quandoTirar(apagaEstados);
